// The live Markdown page: ImGee's Markdown (C++), compiled to WebAssembly, draws the text of the page's edit box.
// The page (shell.html) has the edit box, the examples, the theme and the zoom, and calls the functions exported at
// the end. Derived from ImGee's own playground (external/ImGee/tools/wasm_playground, BSD-3-Clause, Steven L.
// Goldberg). Fonts, sizes, image and tags are those of imgee's Python examples (PI_ImgeeMarkdown.py).
#include <emscripten.h>
#include <emscripten/html5.h>
#include <SDL.h>
#include <GLES3/gl3.h>

#include "imgui.h"
#include "imgui_impl_opengl3.h"
#include "imgui_impl_sdl2.h"
#include "../cpp/imgui193_compat.h"
#include "imgee.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

EM_JS(void, js_copy, (const char* text), {
    if (navigator.clipboard) navigator.clipboard.writeText(UTF8ToString(text)).catch(function() {});
});
EM_JS(void, js_open_url, (const char* url), {
    var s = UTF8ToString(url);
    if (/^https?:/.test(s)) window.open(s, "_blank", "noopener,noreferrer");
});
EM_JS(void, js_ready, (), { if (window.pageReady) window.pageReady(); });

static SDL_Window* g_window = nullptr;
static int g_css_w = 0, g_css_h = 0, g_fb_w = 0, g_fb_h = 0;
static std::string g_markdown;
static int g_document = 0;                              // a new number for each example: fresh sort, sizes, scroll
static ImGui::ZoomableViewportState g_viewport;
static GLuint g_image = 0;
static const int IMAGE_W = 160, IMAGE_H = 90;

// ---- what ImGee asks of its host -----------------------------------------------------------------------------

static void copy_text(ImGuiContext*, const char* text) { js_copy(text ? text : ""); }
static void copy_markdown(const char* text, void*) { js_copy(text ? text : ""); }

static ImTextureID create_texture(const unsigned char* rgba, int w, int h, void*) {
    if (!rgba || w <= 0 || h <= 0) return (ImTextureID)0;
    GLuint t = 0;
    glGenTextures(1, &t);
    glBindTexture(GL_TEXTURE_2D, t);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, rgba);
    return (ImTextureID)(uintptr_t)t;
}

static void delete_texture(ImTextureID id, void*) {
    GLuint t = (GLuint)(uintptr_t)id;
    if (t) glDeleteTextures(1, &t);
}

static ImTextureID named_texture(const char* name, ImVec2* size, void*) {      // the examples' image
    if (!name || std::strcmp(name, "md_example") != 0) return (ImTextureID)0;
    if (size) *size = ImVec2((float)IMAGE_W, (float)IMAGE_H);
    return (ImTextureID)(uintptr_t)g_image;
}

static void open_link(ImGui::MarkdownLinkCallbackData data) {
    if (!data.isImage && data.link && data.linkLength > 0)
        js_open_url(std::string(data.link, (size_t)data.linkLength).c_str());
}

static void make_image() {                              // as gradient_png() in PI_ImgeeMarkdown.py
    std::vector<unsigned char> px;
    for (int y = 0; y < IMAGE_H; y++)
        for (int x = 0; x < IMAGE_W; x++) {
            px.push_back((unsigned char)(x * 255 / IMAGE_W));
            px.push_back((unsigned char)(y * 255 / IMAGE_H));
            px.push_back(160);
            px.push_back(255);
        }
    g_image = (GLuint)(uintptr_t)create_texture(px.data(), IMAGE_W, IMAGE_H, nullptr);
}

static void load_fonts() {                              // as imgee.load_fonts() (cpp/runtime.cpp), at 16
    using R = ImGui::ImFontRole;
    const float size = 16.0f;
    ImFontAtlas* atlas = ImGui::GetIO().Fonts;
    auto add = [&](const char* file, float scale) {
        return atlas->AddFontFromFileTTF((std::string("/fonts/") + file).c_str(), size * scale);
    };
    ImFont* regular = add("Roboto-Regular.ttf", 1.0f);
    ImGui::GetIO().FontDefault = regular;
    ImGui::GetStyle().FontSizeBase = size;
    ImFont* bold = add("Roboto-Bold.ttf", 1.0f);
    ImFont* mono = add("RobotoMono-Regular.ttf", 1.0f);
    const std::pair<R, ImFont*> roles[] = {
        {R::Regular, regular}, {R::Bold, bold}, {R::Italic, add("Roboto-Italic.ttf", 1.0f)},
        {R::BoldItalic, add("Roboto-BoldItalic.ttf", 1.0f)}, {R::Monospace, mono}, {R::MonospaceMedium, mono},
        {R::Small, add("Roboto-Regular.ttf", 0.85f)}, {R::Title, add("Roboto-Bold.ttf", 1.25f)},
        {R::BoldLarge, add("Roboto-Bold.ttf", 1.5f)}, {R::Heading3, add("Roboto-Bold.ttf", 1.12f)}};
    for (const auto& r : roles) ImGui::SetFontRole(r.first, r.second);

    static ImGui::MarkdownConfig cfg;
    cfg.regularFont = regular;
    cfg.boldFont = bold;
    cfg.italicFont = ImGui::GetFont(R::Italic);
    cfg.boldItalicFont = ImGui::GetFont(R::BoldItalic);
    cfg.monoFont = mono;
    cfg.h1Font = cfg.headingFormats[0].font = ImGui::GetFont(R::BoldLarge);
    cfg.h2Font = cfg.headingFormats[1].font = ImGui::GetFont(R::Title);
    cfg.h3Font = cfg.headingFormats[2].font = ImGui::GetFont(R::Heading3);
    cfg.linkCallback = &open_link;
    cfg.tooltipCallback = &ImGui::defaultMarkdownTooltipCallback;
    cfg.setClipboardTextFn = &copy_markdown;
    ImGui::SetDefaultMarkdownConfig(&cfg);
}

// ---- drawing ---------------------------------------------------------------------------------------------------

static void fit_canvas() {                              // the canvas follows its element's size, at full resolution
    double w = 0, h = 0, dpr = std::clamp(emscripten_get_device_pixel_ratio(), 1.0, 3.0);
    emscripten_get_element_css_size("#canvas", &w, &h);
    int cw = std::max(100, (int)std::lround(w)), ch = std::max(100, (int)std::lround(h));
    int fw = (int)std::lround(cw * dpr), fh = (int)std::lround(ch * dpr);
    if (cw == g_css_w && ch == g_css_h && fw == g_fb_w && fh == g_fb_h) return;
    g_css_w = cw; g_css_h = ch; g_fb_w = fw; g_fb_h = fh;
    if (g_window) SDL_SetWindowSize(g_window, cw, ch);
    emscripten_set_canvas_element_size("#canvas", fw, fh);
}

static void frame() {
    fit_canvas();
    SDL_Event ev;
    while (SDL_PollEvent(&ev)) ImGui_ImplSDL2_ProcessEvent(&ev);
    ImGui_ImplOpenGL3_NewFrame();
    ImGui_ImplSDL2_NewFrame();
    ImGuiIO& io = ImGui::GetIO();
    io.DisplaySize = ImVec2((float)g_css_w, (float)g_css_h);
    io.DisplayFramebufferScale = ImVec2((float)g_fb_w / (float)g_css_w, (float)g_fb_h / (float)g_css_h);
    ImGui::NewFrame();

    ImGui::SetNextWindowPos(ImVec2(0, 0));
    ImGui::SetNextWindowSize(io.DisplaySize);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowRounding, 0.0f);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowBorderSize, 0.0f);
    ImGui::Begin("##page", nullptr, ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_NoMove
                                    | ImGuiWindowFlags_NoSavedSettings | ImGuiWindowFlags_NoScrollWithMouse);
    ImGui::PushID(g_document);
    if (ImGui::BeginZoomedViewport("##zoomed", g_viewport, ImVec2(0, 0), 0)) ImGui::Markdown::TextWrapped(g_markdown);
    ImGui::EndZoomedViewport(g_viewport);
    ImGui::PopID();
    ImGui::End();
    ImGui::PopStyleVar(2);

    ImGui::Render();
    ImVec4 bg = ImGui::GetStyleColorVec4(ImGuiCol_WindowBg);
    glViewport(0, 0, g_fb_w, g_fb_h);
    glClearColor(bg.x, bg.y, bg.z, 1.0f);
    glClear(GL_COLOR_BUFFER_BIT);
    ImGui_ImplOpenGL3_RenderDrawData(ImGui::GetDrawData());
    SDL_GL_SwapWindow(g_window);
}

// ---- called by the page ----------------------------------------------------------------------------------------

extern "C" {
EMSCRIPTEN_KEEPALIVE void set_markdown(const char* text, int fresh) {
    g_markdown = text;
    if (fresh) g_document++;
}
EMSCRIPTEN_KEEPALIVE void set_theme(int i) {            // the order of imgee.themes.THEME_NAMES
    switch (i) {
    case 1: ImGui::StyleColorsRusty(); break;
    case 2: ImGui::StyleColorsDark(); break;
    case 3: ImGui::StyleColorsClassic(); break;
    case 4: ImGui::StyleColorsLight(); break;
    case 5: ImGui::StyleColorsPaperLight(); break;
    default: ImGui::StyleColorsCharcoal(); break;
    }
}
EMSCRIPTEN_KEEPALIVE void set_zoom(float zoom) { g_viewport.zoom = zoom; }
}

int main() {
    // Keys go to the canvas only when it has the focus: else SDL takes what is typed in the page's edit box.
    SDL_SetHint(SDL_HINT_EMSCRIPTEN_KEYBOARD_ELEMENT, "#canvas");
    if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_TIMER) != 0) {
        std::fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return 1;
    }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_ES);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 0);
    fit_canvas();
    g_window = SDL_CreateWindow("ImGee Markdown", 0, 0, g_css_w, g_css_h,
                                SDL_WINDOW_OPENGL | SDL_WINDOW_RESIZABLE | SDL_WINDOW_ALLOW_HIGHDPI);
    SDL_GLContext gl = g_window ? SDL_GL_CreateContext(g_window) : nullptr;
    if (!gl) {
        std::fprintf(stderr, "no WebGL2 window: %s\n", SDL_GetError());
        return 1;
    }
    emscripten_set_canvas_element_size("#canvas", g_fb_w, g_fb_h);
    IMGUI_CHECKVERSION();
    ImGui::CreateContext();
    ImGui::GetIO().IniFilename = nullptr;
    ImGui_ImplSDL2_InitForOpenGL(g_window, gl);
    ImGui_ImplOpenGL3_Init("#version 300 es");
    ImGui::GetPlatformIO().Platform_SetClipboardTextFn = &copy_text;        // (after SDL2's Init, which sets its own)
    set_theme(0);
    load_fonts();
    make_image();
    ImGee::HostBackend host;
    host.CreateTextureRGBA8 = &create_texture;
    host.DeleteTexture = &delete_texture;
    host.ResolveNamedTexture = &named_texture;
    ImGee::SetHostBackend(host);
    ImGui::RegisterMarkdownStyleTag("mdx_alarm", "bg=#ff4444 fg=#ffffff bold");
    ImGui::RegisterMarkdownTagAlias("mdx_key", "press <kbd>%s</kbd>");
    g_viewport.min_zoom = 0.5f;
    g_viewport.max_zoom = 2.0f;
    js_ready();
    emscripten_set_main_loop(&frame, 0, false);
    return 0;
}
