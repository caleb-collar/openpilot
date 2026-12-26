import ast
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]

# Frozen API surface of comma-deps-raylib 6.0.0.1.post115 (pinned in uv.lock):
# raylib_nb/__init__.pyi + raylib_nb/cpu.pyi.
RL_FUNCS: dict[str, tuple[int, int]] = {
  "begin_drawing": (0, 0),
  "begin_scissor_mode": (4, 4),
  "begin_shader_mode": (1, 1),
  "begin_texture_mode": (1, 1),
  "check_collision_point_rec": (2, 2),
  "check_collision_recs": (2, 2),
  "clear_background": (1, 1),
  "close_window": (0, 0),
  "color_from_hsv": (3, 3),
  "color_to_hsv": (1, 1),
  "draw_circle": (4, 4),
  "draw_circle_gradient": (4, 4),
  "draw_circle_v": (3, 3),
  "draw_fps": (2, 2),
  "draw_line": (5, 5),
  "draw_line_ex": (4, 4),
  "draw_rectangle": (5, 5),
  "draw_rectangle_gradient_ex": (5, 5),
  "draw_rectangle_gradient_h": (6, 6),
  "draw_rectangle_gradient_v": (6, 6),
  "draw_rectangle_lines": (5, 5),
  "draw_rectangle_lines_ex": (3, 3),
  "draw_rectangle_rec": (2, 2),
  "draw_rectangle_rounded": (4, 4),
  "draw_rectangle_rounded_lines_ex": (5, 5),
  "draw_ring": (7, 7),
  "draw_spline_linear": (4, 4),
  "draw_text_ex": (6, 6),
  "draw_texture": (4, 4),
  "draw_texture_ex": (5, 5),
  "draw_texture_pro": (6, 6),
  "draw_texture_v": (3, 3),
  "draw_triangle_fan": (3, 3),
  "draw_triangle_strip": (3, 3),
  "end_drawing": (0, 0),
  "end_scissor_mode": (0, 0),
  "end_shader_mode": (0, 0),
  "end_texture_mode": (0, 0),
  "fade": (2, 2),
  "gen_image_color": (3, 3),
  "gen_texture_mipmaps": (1, 1),
  "get_char_pressed": (0, 0),
  "get_collision_rec": (2, 2),
  "get_font_default": (0, 0),
  "get_fps": (0, 0),
  "get_frame_time": (0, 0),
  "get_key_pressed": (0, 0),
  "get_monitor_height": (1, 1),
  "get_monitor_width": (1, 1),
  "get_mouse_position": (0, 0),
  "get_mouse_wheel_move": (0, 0),
  "get_shader_location": (2, 2),
  "get_time": (0, 0),
  "get_touch_position": (1, 1),
  "image_alpha_premultiply": (1, 1),
  "image_flip_horizontal": (1, 1),
  "image_resize": (3, 3),
  "init_window": (3, 3),
  "is_key_down": (1, 1),
  "is_key_pressed": (1, 1),
  "is_key_released": (1, 1),
  "is_mouse_button_down": (1, 1),
  "is_mouse_button_pressed": (1, 1),
  "is_mouse_button_released": (1, 1),
  "is_window_ready": (0, 0),
  "load_font_ex": (4, 4),
  "load_image": (1, 1),
  "load_image_from_screen": (0, 0),
  "load_image_from_texture": (1, 1),
  "load_render_texture": (2, 2),
  "load_shader_from_memory": (2, 2),
  "load_texture_from_image": (1, 1),
  "matrix_ortho": (6, 6),
  "measure_text_ex": (4, 4),
  "poll_input_events": (0, 0),
  "rl_pop_matrix": (0, 0),
  "rl_push_matrix": (0, 0),
  "rl_scalef": (3, 3),
  "rl_translatef": (3, 3),
  "set_config_flags": (1, 1),
  "set_mouse_scale": (2, 2),
  "set_shader_value": (4, 4),
  "set_shader_value_matrix": (3, 3),
  "set_shader_value_texture": (3, 3),
  "set_shader_value_v": (5, 5),
  "set_target_fps": (1, 1),
  "set_texture_filter": (2, 2),
  "set_texture_wrap": (2, 2),
  "set_trace_log_callback": (1, 1),
  "set_trace_log_level": (1, 1),
  "trace_log": (2, 2),
  "unload_font": (1, 1),
  "unload_image": (1, 1),
  "unload_render_texture": (1, 1),
  "unload_shader": (1, 1),
  "unload_texture": (1, 1),
  "update_texture": (2, 2),
  "window_should_close": (0, 0),
}

RL_NON_FUNC_ATTRS: frozenset[str] = frozenset({
  "BEIGE", "BLACK", "BLANK", "BLUE", "BROWN", "Color", "ConfigFlags",
  "DARKBLUE", "DARKBROWN", "DARKGRAY", "DARKGREEN", "DARKPURPLE",
  "FLAG_BORDERLESS_WINDOWED_MODE", "FLAG_FULLSCREEN_MODE", "FLAG_INTERLACED_HINT",
  "FLAG_MSAA_4X_HINT", "FLAG_VSYNC_HINT", "FLAG_WINDOW_ALWAYS_RUN",
  "FLAG_WINDOW_HIDDEN", "FLAG_WINDOW_HIGHDPI", "FLAG_WINDOW_MAXIMIZED",
  "FLAG_WINDOW_MINIMIZED", "FLAG_WINDOW_MOUSE_PASSTHROUGH", "FLAG_WINDOW_RESIZABLE",
  "FLAG_WINDOW_TOPMOST", "FLAG_WINDOW_TRANSPARENT", "FLAG_WINDOW_UNDECORATED",
  "FLAG_WINDOW_UNFOCUSED", "Font", "GOLD", "GRAY", "GREEN", "GlyphInfo", "Image",
  "KEY_A", "KEY_APOSTROPHE", "KEY_B", "KEY_BACK", "KEY_BACKSLASH", "KEY_BACKSPACE",
  "KEY_C", "KEY_CAPS_LOCK", "KEY_COMMA", "KEY_D", "KEY_DELETE", "KEY_DOWN",
  "KEY_E", "KEY_EIGHT", "KEY_END", "KEY_ENTER", "KEY_EQUAL", "KEY_ESCAPE",
  "KEY_F", "KEY_F1", "KEY_F10", "KEY_F11", "KEY_F12", "KEY_F2", "KEY_F3", "KEY_F4",
  "KEY_F5", "KEY_F6", "KEY_F7", "KEY_F8", "KEY_F9", "KEY_FIVE", "KEY_FOUR",
  "KEY_G", "KEY_GRAVE", "KEY_H", "KEY_HOME", "KEY_I", "KEY_INSERT", "KEY_J",
  "KEY_K", "KEY_KB_MENU", "KEY_KP_0", "KEY_KP_1", "KEY_KP_2", "KEY_KP_3",
  "KEY_KP_4", "KEY_KP_5", "KEY_KP_6", "KEY_KP_7", "KEY_KP_8", "KEY_KP_9",
  "KEY_KP_ADD", "KEY_KP_DECIMAL", "KEY_KP_DIVIDE", "KEY_KP_ENTER", "KEY_KP_EQUAL",
  "KEY_KP_MULTIPLY", "KEY_KP_SUBTRACT", "KEY_L", "KEY_LEFT", "KEY_LEFT_ALT",
  "KEY_LEFT_BRACKET", "KEY_LEFT_CONTROL", "KEY_LEFT_SHIFT", "KEY_LEFT_SUPER",
  "KEY_M", "KEY_MENU", "KEY_MINUS", "KEY_N", "KEY_NINE", "KEY_NULL", "KEY_NUM_LOCK",
  "KEY_O", "KEY_ONE", "KEY_P", "KEY_PAGE_DOWN", "KEY_PAGE_UP", "KEY_PAUSE",
  "KEY_PERIOD", "KEY_PRINT_SCREEN", "KEY_Q", "KEY_R", "KEY_RIGHT", "KEY_RIGHT_ALT",
  "KEY_RIGHT_BRACKET", "KEY_RIGHT_CONTROL", "KEY_RIGHT_SHIFT", "KEY_RIGHT_SUPER",
  "KEY_S", "KEY_SCROLL_LOCK", "KEY_SEMICOLON", "KEY_SEVEN", "KEY_SIX", "KEY_SLASH",
  "KEY_SPACE", "KEY_T", "KEY_TAB", "KEY_THREE", "KEY_TWO", "KEY_U", "KEY_UP",
  "KEY_V", "KEY_VOLUME_DOWN", "KEY_VOLUME_UP", "KEY_W", "KEY_X", "KEY_Y", "KEY_Z",
  "KEY_ZERO", "KeyboardKey", "LIGHTGRAY", "LIME", "LOG_ALL", "LOG_DEBUG",
  "LOG_ERROR", "LOG_FATAL", "LOG_INFO", "LOG_NONE", "LOG_TRACE", "LOG_WARNING",
  "MAGENTA", "MAROON", "MOUSE_BUTTON_BACK", "MOUSE_BUTTON_EXTRA",
  "MOUSE_BUTTON_FORWARD", "MOUSE_BUTTON_LEFT", "MOUSE_BUTTON_MIDDLE",
  "MOUSE_BUTTON_RIGHT", "MOUSE_BUTTON_SIDE", "Matrix", "MouseButton", "ORANGE",
  "PINK", "PIXELFORMAT_COMPRESSED_ASTC_4x4_RGBA",
  "PIXELFORMAT_COMPRESSED_ASTC_8x8_RGBA", "PIXELFORMAT_COMPRESSED_DXT1_RGB",
  "PIXELFORMAT_COMPRESSED_DXT1_RGBA", "PIXELFORMAT_COMPRESSED_DXT3_RGBA",
  "PIXELFORMAT_COMPRESSED_DXT5_RGBA", "PIXELFORMAT_COMPRESSED_ETC1_RGB",
  "PIXELFORMAT_COMPRESSED_ETC2_EAC_RGBA", "PIXELFORMAT_COMPRESSED_ETC2_RGB",
  "PIXELFORMAT_COMPRESSED_PVRT_RGB", "PIXELFORMAT_COMPRESSED_PVRT_RGBA",
  "PIXELFORMAT_UNCOMPRESSED_GRAYSCALE", "PIXELFORMAT_UNCOMPRESSED_GRAY_ALPHA",
  "PIXELFORMAT_UNCOMPRESSED_R16", "PIXELFORMAT_UNCOMPRESSED_R16G16B16",
  "PIXELFORMAT_UNCOMPRESSED_R16G16B16A16", "PIXELFORMAT_UNCOMPRESSED_R32",
  "PIXELFORMAT_UNCOMPRESSED_R32G32B32", "PIXELFORMAT_UNCOMPRESSED_R32G32B32A32",
  "PIXELFORMAT_UNCOMPRESSED_R4G4B4A4", "PIXELFORMAT_UNCOMPRESSED_R5G5B5A1",
  "PIXELFORMAT_UNCOMPRESSED_R5G6B5", "PIXELFORMAT_UNCOMPRESSED_R8G8B8",
  "PIXELFORMAT_UNCOMPRESSED_R8G8B8A8", "PURPLE", "PixelFormat",
  "RAYLIB_VERSION_MAJOR", "RAYWHITE", "RED", "Rectangle", "RenderTexture",
  "RenderTexture2D", "SHADER_UNIFORM_FLOAT", "SHADER_UNIFORM_INT",
  "SHADER_UNIFORM_IVEC2", "SHADER_UNIFORM_IVEC3", "SHADER_UNIFORM_IVEC4",
  "SHADER_UNIFORM_SAMPLER2D", "SHADER_UNIFORM_UINT", "SHADER_UNIFORM_UIVEC2",
  "SHADER_UNIFORM_UIVEC3", "SHADER_UNIFORM_UIVEC4", "SHADER_UNIFORM_VEC2",
  "SHADER_UNIFORM_VEC3", "SHADER_UNIFORM_VEC4", "SKYBLUE", "Shader",
  "ShaderUniformDataType", "TEXTURE_FILTER_ANISOTROPIC_16X",
  "TEXTURE_FILTER_ANISOTROPIC_4X", "TEXTURE_FILTER_ANISOTROPIC_8X",
  "TEXTURE_FILTER_BILINEAR", "TEXTURE_FILTER_POINT", "TEXTURE_FILTER_TRILINEAR",
  "TEXTURE_WRAP_CLAMP", "TEXTURE_WRAP_MIRROR_CLAMP", "TEXTURE_WRAP_MIRROR_REPEAT",
  "TEXTURE_WRAP_REPEAT", "Texture", "Texture2D", "TextureFilter", "TextureWrap",
  "TraceLogLevel", "VIOLET", "Vector2", "Vector3", "Vector4", "WHITE", "YELLOW",
  "cpu",
  # Runtime-patched by GuiApplication._patch_text_functions / _patch_scissor_mode
  "_orig_draw_text_ex", "_orig_begin_scissor_mode",
})

RL_ALLOWED_ATTRS: frozenset[str] = frozenset(RL_FUNCS.keys()) | RL_NON_FUNC_ATTRS

CPU_FUNCS: dict[str, tuple[int, int]] = {
  "target": (4, 4),
  "target_raylib": (0, 0),
  "screen": (0, 0),
  "rect": (8, 8),
  "triangles": (3, 3),
  "polygon": (2, 5),
  "blit": (11, 11),
  "nv12": (10, 10),
}

CPU_ALLOWED_ATTRS: frozenset[str] = frozenset(CPU_FUNCS.keys()) | frozenset({
  "TRIANGLE_FAN", "TRIANGLE_LIST", "TRIANGLE_STRIP", "software",
})


def _run_subprocess(code: str) -> subprocess.CompletedProcess[str]:
  env = dict(os.environ)
  env["PYTHONPATH"] = str(REPO) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
  return subprocess.run([sys.executable, "-c", code], cwd=REPO, env=env, capture_output=True, text=True, timeout=60)


def _is_bytes_expr(node: ast.AST) -> bool:
  if isinstance(node, ast.Constant) and isinstance(node.value, bytes):
    return True
  if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "encode":
    return True
  return False


def test_no_invalid_raylib_nb_calls_across_repo():
  """Regression: Openpilot 1.0 uses raylib_nb (nanobind), which does NOT bind pyray helpers like load_texture."""
  for removed in ("load_texture", "export_image", "take_screenshot"):
    assert removed not in RL_ALLOWED_ATTRS

  errors: list[str] = []
  py_files = list((REPO / "openpilot").rglob("*.py")) + [REPO / "preview_screensaver.py"]

  for path in py_files:
    rel = path.relative_to(REPO)
    try:
      tree = ast.parse(path.read_bytes(), filename=str(rel))
    except SyntaxError:
      continue

    imports_raylib_nb = any(
      isinstance(n, ast.Import) and any(a.name == "raylib_nb" and (a.asname or a.name) == "rl" for a in n.names)
      for n in ast.walk(tree)
    )
    if not imports_raylib_nb:
      continue

    for node in ast.walk(tree):
      if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "rl":
        if node.attr not in RL_ALLOWED_ATTRS:
          errors.append(f"{rel}:{node.lineno} references missing raylib_nb attribute rl.{node.attr}")
      elif (
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Attribute)
        and isinstance(node.value.value, ast.Name)
        and node.value.value.id == "rl"
        and node.value.attr == "cpu"
      ):
        if node.attr not in CPU_ALLOWED_ATTRS:
          errors.append(f"{rel}:{node.lineno} references missing raylib_nb.cpu attribute rl.cpu.{node.attr}")

      if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        has_star = any(isinstance(a, ast.Starred) for a in node.args) or any(k.arg is None for k in node.keywords)
        if isinstance(node.func.value, ast.Name) and node.func.value.id == "rl":
          fn = node.func.attr
          if fn in RL_FUNCS and not has_star:
            lo, hi = RL_FUNCS[fn]
            argc = len(node.args) + len(node.keywords)
            if not (lo <= argc <= hi):
              errors.append(f"{rel}:{node.lineno} rl.{fn} called with {argc} args (expected {lo}..{hi})")
          if fn == "init_window" and len(node.args) >= 3 and _is_bytes_expr(node.args[2]):
            errors.append(f"{rel}:{node.lineno} rl.init_window title must be str, not bytes")
          if fn == "load_image" and len(node.args) >= 1 and _is_bytes_expr(node.args[0]):
            errors.append(f"{rel}:{node.lineno} rl.load_image path must be str, not bytes")
        elif (
          isinstance(node.func.value, ast.Attribute)
          and isinstance(node.func.value.value, ast.Name)
          and node.func.value.value.id == "rl"
          and node.func.value.attr == "cpu"
        ):
          fn = node.func.attr
          if fn in CPU_FUNCS and not has_star:
            lo, hi = CPU_FUNCS[fn]
            argc = len(node.args) + len(node.keywords)
            if not (lo <= argc <= hi):
              errors.append(f"{rel}:{node.lineno} rl.cpu.{fn} called with {argc} args (expected {lo}..{hi})")

  assert not errors, "\n".join(errors)


STRICT_RAYLIB_STUB = """
import struct
import types
from enum import IntEnum


def make_strict_raylib_nb():
  state = {
    'window_ready': True,
    'load_image_calls': 0,
    'live_images': set(),
    'live_textures': set(),
    'next_id': 1,
    'fail_load_image': None,
    'screen_size': (536, 240),
  }

  class ConfigFlags(IntEnum):
    FLAG_WINDOW_HIDDEN = 128

  class KeyboardKey(IntEnum):
    KEY_THREE = 51
    KEY_FOUR = 52
    KEY_S = 83
    KEY_Q = 81

  class TextureWrap(IntEnum):
    TEXTURE_WRAP_REPEAT = 0
    TEXTURE_WRAP_CLAMP = 1

  class Vector2:
    def __init__(self, x=0.0, y=0.0):
      self.x = float(x)
      self.y = float(y)

  class Rectangle:
    def __init__(self, x=0.0, y=0.0, width=0.0, height=0.0):
      self.x = float(x)
      self.y = float(y)
      self.width = float(width)
      self.height = float(height)

  class Color:
    def __init__(self, r=0, g=0, b=0, a=0):
      for ch in (r, g, b, a):
        if not isinstance(ch, int) or isinstance(ch, bool) or not (0 <= ch <= 255):
          raise TypeError(f'Color channel must be uint8 int, got {ch!r}')
      self.r, self.g, self.b, self.a = r, g, b, a

  class Image:
    def __init__(self, width=0, height=0, raw=b''):
      self._handle = state['next_id']
      state['next_id'] += 1
      self.width = width
      self.height = height
      self._raw = raw

    def to_bytes(self, size):
      assert size == len(self._raw), f'expected {len(self._raw)} bytes, got {size}'
      return self._raw

  class Texture:
    def __init__(self, id=0, width=0, height=0):
      self.id = id
      self.width = width
      self.height = height

  mod = types.ModuleType('raylib_nb')
  mod.ConfigFlags = ConfigFlags
  mod.KeyboardKey = KeyboardKey
  mod.TextureWrap = TextureWrap
  mod.Vector2 = Vector2
  mod.Rectangle = Rectangle
  mod.Color = Color
  mod.Image = Image
  mod.Texture = Texture

  def set_config_flags(flags):
    assert isinstance(flags, int)

  def init_window(w, h, title):
    if not isinstance(title, str):
      raise TypeError(f'init_window title must be str, got {type(title).__name__}')
    state['window_ready'] = True
    state['screen_size'] = (int(w), int(h))

  def close_window():
    state['window_ready'] = False

  def is_window_ready():
    return state['window_ready']

  def window_should_close():
    return True

  def set_target_fps(fps):
    assert isinstance(fps, int)

  def get_frame_time():
    return 1.0 / 60.0

  def begin_drawing():
    pass

  def end_drawing():
    pass

  def clear_background(color):
    assert isinstance(color, Color)

  def draw_circle(cx, cy, radius, color):
    assert isinstance(cx, int) and isinstance(cy, int) and isinstance(color, Color)

  def draw_line(x1, y1, x2, y2, color):
    assert all(isinstance(v, int) for v in (x1, y1, x2, y2)) and isinstance(color, Color)

  def draw_line_ex(p1, p2, thick, color):
    assert isinstance(p1, Vector2) and isinstance(p2, Vector2) and isinstance(color, Color)

  def draw_rectangle(x, y, w, h, color):
    assert all(isinstance(v, int) for v in (x, y, w, h)) and isinstance(color, Color)

  def draw_triangle_fan(pts, count, color):
    assert len(pts) == count and isinstance(color, Color)

  def draw_texture_pro(tex, src, dst, origin, rot, tint):
    assert isinstance(tex, Texture) and tex.id > 0 and tex.width > 0 and tex.height > 0
    assert isinstance(src, Rectangle) and isinstance(dst, Rectangle) and isinstance(origin, Vector2) and isinstance(tint, Color)

  def load_image(path):
    if not isinstance(path, str):
      raise TypeError(f'load_image path must be str, got {type(path).__name__}')
    state['load_image_calls'] += 1
    if state['fail_load_image'] == 'raise':
      raise RuntimeError('corrupt png')
    if state['fail_load_image'] == 'empty':
      img = Image(0, 0)
      state['live_images'].add(img._handle)
      return img
    with open(path, 'rb') as f:
      hdr = f.read(24)
    assert hdr[:8] == b'\\x89PNG\\r\\n\\x1a\\n', f'{path} is not a PNG'
    w, h = struct.unpack('>II', hdr[16:24])
    img = Image(w, h)
    state['live_images'].add(img._handle)
    return img

  def load_image_from_screen():
    w, h = state['screen_size']
    raw = bytes([13, 2, 33, 255]) * (w * h)
    img = Image(w, h, raw)
    state['live_images'].add(img._handle)
    return img

  def unload_image(img):
    state['live_images'].discard(img._handle)

  def load_texture_from_image(img):
    assert isinstance(img, Image) and img.width > 0 and img.height > 0
    tex = Texture(state['next_id'], img.width, img.height)
    state['next_id'] += 1
    state['live_textures'].add(tex.id)
    return tex

  def set_texture_wrap(tex, wrap):
    assert isinstance(tex, Texture) and isinstance(wrap, int)

  def unload_texture(tex):
    state['live_textures'].discard(tex.id)

  for fn in (
    set_config_flags, init_window, close_window, is_window_ready, window_should_close,
    set_target_fps, get_frame_time, begin_drawing, end_drawing, clear_background,
    draw_circle, draw_line, draw_line_ex, draw_rectangle, draw_triangle_fan,
    draw_texture_pro, load_image, load_image_from_screen, unload_image,
    load_texture_from_image, set_texture_wrap, unload_texture,
  ):
    setattr(mod, fn.__name__, fn)

  return mod, state
"""


def test_screensaver_lifecycle_with_strict_raylib_nb_stub():
  """Regression: ScreenSaverSP must load textures via raylib_nb load_image + load_texture_from_image without crashing UI."""
  code = STRICT_RAYLIB_STUB + """
import sys
import types

rl, state = make_strict_raylib_nb()
assert not hasattr(rl, 'load_texture')
sys.modules['raylib_nb'] = rl
sys.modules['PIL'] = None

# Minimal stubs for openpilot UI base classes so this runs without native AGNOS libraries.
hw_mod = types.ModuleType('openpilot.common.hardware')
hw_mod.HARDWARE = types.SimpleNamespace(get_device_type=lambda: 'mici')
sys.modules['openpilot.common.hardware'] = hw_mod

app_mod = types.ModuleType('openpilot.system.ui.lib.application')
app_mod.gui_app = types.SimpleNamespace(width=536, height=240, pop_widget=lambda: None)
sys.modules['openpilot.system.ui.lib.application'] = app_mod

widgets_mod = types.ModuleType('openpilot.system.ui.widgets')
class _Widget:
  def __init__(self):
    self._rect = rl.Rectangle(0, 0, 0, 0)
  @property
  def rect(self):
    return self._rect
  def set_rect(self, r):
    self._rect = r
  def hide_event(self):
    pass
  def _update_state(self):
    pass
  def _handle_mouse_release(self, mouse_pos):
    return None
widgets_mod.Widget = _Widget
sys.modules['openpilot.system.ui.widgets'] = widgets_mod

from openpilot.system.ui.sunnypilot.widgets.screen_saver import ScreenSaverSP, draw_screensaver

class _FakeParams:
  def get(self, key, return_default=False):
    return 120 if key == 'ScreenSaverTimeout' else None

# 1. Deferred window readiness: initialize() before window ready must not attempt texture load yet.
state['window_ready'] = False
ss = ScreenSaverSP(params=_FakeParams())
assert ss.covers_screen is True
ss.initialize()
assert ss.is_active is True
assert ss.was_dismissed is False
assert state['load_image_calls'] == 0
assert ss._textures_loaded is False

# 2. Once window is ready, _render() loads all 3 textures and frees all temporary Images.
state['window_ready'] = True
ss._update_state()
ss._render(rl.Rectangle(0, 0, 536, 240))
assert state['load_image_calls'] == 3
assert len(state['live_images']) == 0
assert ss.texture is not None and ss.texture.id > 0
assert ss.gp_texture is not None and ss.gp_texture.id > 0
assert ss.vehicle_texture is not None and ss.vehicle_texture.id > 0

# Re-initializing does not reload/leak textures.
ss.initialize()
assert state['load_image_calls'] == 3

# 3. Render both Comma 4 (mici) and Comma 3X (tizi) across sparkle animation timestamps + degenerate sizes.
for t in (0.0, 0.5, 1.0, 2.1, 3.9):
  draw_screensaver(536, 240, True, 12.5, ss.texture, ss.gp_texture, ss.vehicle_texture, t)
  draw_screensaver(2160, 1080, False, 25.0, ss.texture, ss.gp_texture, ss.vehicle_texture, t)
draw_screensaver(0, 0, True, 0.0, ss.texture, ss.gp_texture, ss.vehicle_texture, 0.0)
draw_screensaver(50, 40, True, 0.0, ss.texture, ss.gp_texture, ss.vehicle_texture, 0.0)

# 4. Timeout expiry and hide_event reset.
import time
ss._start_time = time.monotonic() - 10.0
ss._screensaver_timeout = 1
ss._update_state()
assert ss.was_dismissed is True
assert ss.is_active is False
ss.hide_event()
assert ss.was_dismissed is False
assert ss.is_active is False

# 5. Resilience when load_image raises or returns an empty image: never crash UI.
for mode in ('raise', 'empty'):
  state['fail_load_image'] = mode
  ss_bad = ScreenSaverSP(params=_FakeParams())
  ss_bad.initialize()
  assert ss_bad.texture is None and ss_bad.gp_texture is None and ss_bad.vehicle_texture is None
  assert len(state['live_images']) == 0
  ss_bad._render(rl.Rectangle(0, 0, 536, 240))

print('OK')
"""
  res = _run_subprocess(code)
  assert res.returncode == 0, res.stdout + res.stderr
  assert "OK" in res.stdout


def test_device_sp_park_drive_transitions_and_nav_stack_dismissal():
  """Regression: DeviceSP must safely handle Park->screensaver->Drive transitions even with stacked dialogs or init errors."""
  code = """
import sys
import types

class _FakeGuiApp:
  def __init__(self):
    self._nav_stack = []
    self.target_fps = 60

  def push_widget(self, widget):
    if widget in self._nav_stack:
      return
    self._nav_stack.append(widget)

  def pop_widget(self, idx=None):
    if len(self._nav_stack) < 2:
      return
    idx_to_pop = len(self._nav_stack) - 1 if idx is None else idx
    if idx_to_pop <= 0 or idx_to_pop >= len(self._nav_stack):
      return
    widget = self._nav_stack.pop(idx_to_pop)
    widget.hide_event()

  def get_active_widget(self):
    return self._nav_stack[-1] if self._nav_stack else None

  def widget_in_stack(self, widget):
    return widget in self._nav_stack

fake_gui_app = _FakeGuiApp()

# Stub heavy transitive dependencies of openpilot.selfdrive.ui.sunnypilot.ui_state
cereal_mod = types.ModuleType('openpilot.cereal')
cereal_mod.messaging = types.SimpleNamespace()
cereal_mod.log = types.SimpleNamespace(
  SelfdriveState=types.SimpleNamespace(
    OpenpilotState=types.SimpleNamespace(preEnabled=1, overriding=2),
    AlertSize=types.SimpleNamespace(none=0),
  )
)
cereal_mod.custom = types.SimpleNamespace(
  ModularAssistiveDrivingSystem=types.SimpleNamespace(
    ModularAssistiveDrivingSystemState=types.SimpleNamespace(paused=1, overriding=2)
  ),
  CarParamsSP=object,
  ModelManagerSP=types.SimpleNamespace(Runner=types.SimpleNamespace(tinygrad=1)),
)
sys.modules['openpilot.cereal'] = cereal_mod

opendbc_structs = types.ModuleType('opendbc.car.structs')
opendbc_structs.car = types.SimpleNamespace(CarParams=object)
sys.modules['opendbc.car.structs'] = opendbc_structs

opendbc_if = types.ModuleType('opendbc.sunnypilot.car.interfaces')
opendbc_if.has_bsm = lambda *a, **k: False
sys.modules['opendbc.sunnypilot.car.interfaces'] = opendbc_if

params_mod = types.ModuleType('openpilot.common.params')
params_mod.Params = object
sys.modules['openpilot.common.params'] = params_mod

swaglog_mod = types.ModuleType('openpilot.common.swaglog')
logged_errors = []
swaglog_mod.cloudlog = types.SimpleNamespace(exception=lambda msg: logged_errors.append(msg))
sys.modules['openpilot.common.swaglog'] = swaglog_mod

display_mod = types.ModuleType('openpilot.selfdrive.ui.sunnypilot.layouts.settings.display')
display_mod.OnroadBrightness = types.SimpleNamespace(AUTO=0, AUTO_DARK=1, SCREEN_OFF=2)
sys.modules['openpilot.selfdrive.ui.sunnypilot.layouts.settings.display'] = display_mod

models_mod = types.ModuleType('openpilot.sunnypilot.models.helpers')
models_mod.ACTIVE_BUNDLE_KEYS = {}
models_mod.get_active_source = lambda **k: 'qcom'
sys.modules['openpilot.sunnypilot.models.helpers'] = models_mod

sl_mod = types.ModuleType('openpilot.sunnypilot.sunnylink.sunnylink_state')
sl_mod.SunnylinkState = object
sys.modules['openpilot.sunnypilot.sunnylink.sunnylink_state'] = sl_mod

app_mod = types.ModuleType('openpilot.system.ui.lib.application')
app_mod.gui_app = fake_gui_app
sys.modules['openpilot.system.ui.lib.application'] = app_mod

ss_mod = types.ModuleType('openpilot.system.ui.sunnypilot.widgets.screen_saver')
ss_mod.ScreenSaverSP = object
sys.modules['openpilot.system.ui.sunnypilot.widgets.screen_saver'] = ss_mod

from openpilot.selfdrive.ui.sunnypilot.ui_state import DeviceSP

class _FakeScreenSaver:
  def __init__(self, fail_init=False):
    self.is_active = False
    self.was_dismissed = False
    self.hide_count = 0
    self._fail_init = fail_init

  def initialize(self):
    if self._fail_init:
      raise RuntimeError('simulated screensaver failure')
    self.is_active = True
    self.was_dismissed = False

  def hide_event(self):
    self.is_active = False
    self.was_dismissed = False
    self.hide_count += 1

class _StubWidget:
  def hide_event(self):
    pass

# 1. Park idle activates screensaver; dialog pushed above it; shifting to Drive still dismisses screensaver cleanly.
home = _StubWidget()
dialog = _StubWidget()
fake_gui_app.push_widget(home)

dev = DeviceSP()
ss = _FakeScreenSaver()
ui_state = types.SimpleNamespace(screensaver=ss, screensaver_enabled=True, boot_offroad_mode=0, params=types.SimpleNamespace(put_bool=lambda *a, **k: None))

dev._set_awake(False, ui_state)
assert dev._blocked_by_screensaver is True
assert fake_gui_app._nav_stack == [home, ss]

# Another dialog pushes over screensaver while offroad.
fake_gui_app.push_widget(dialog)
assert fake_gui_app._nav_stack == [home, ss, dialog]

# Shift into Drive -> wake up -> screensaver must be popped even though dialog is on top.
dev._set_awake(True, ui_state)
assert dev._blocked_by_screensaver is False
assert fake_gui_app._nav_stack == [home, dialog]
assert ss.hide_count == 1

# 2. If screensaver.initialize() raises unexpectedly, DeviceSP must catch it and fall back to sleep instead of crashing UI.
fake_gui_app._nav_stack = [home]
ss_broken = _FakeScreenSaver(fail_init=True)
ui_state.screensaver = ss_broken
dev._set_awake(False, ui_state)
assert dev._blocked_by_screensaver is False
assert fake_gui_app._nav_stack == [home]
assert len(logged_errors) == 1

print('OK')
"""
  res = _run_subprocess(code)
  assert res.returncode == 0, res.stdout + res.stderr
  assert "OK" in res.stdout


def test_preview_screensaver_png_export_and_raylib_nb_compat(tmp_path):
  """Regression: preview_screensaver.py must use raylib_nb APIs (str titles, load_image, Image.to_bytes PNG writer)."""
  out_png = tmp_path / "comma4.png"
  code = STRICT_RAYLIB_STUB + f"""
import struct
import sys
import types
import zlib

rl, state = make_strict_raylib_nb()
sys.modules['raylib_nb'] = rl
sys.modules['PIL'] = None

hw_mod = types.ModuleType('openpilot.common.hardware')
hw_mod.HARDWARE = types.SimpleNamespace(get_device_type=lambda: 'pc')
sys.modules['openpilot.common.hardware'] = hw_mod

app_mod = types.ModuleType('openpilot.system.ui.lib.application')
app_mod.gui_app = types.SimpleNamespace(width=536, height=240, pop_widget=lambda: None)
sys.modules['openpilot.system.ui.lib.application'] = app_mod

widgets_mod = types.ModuleType('openpilot.system.ui.widgets')
widgets_mod.Widget = type('Widget', (), {{}})
sys.modules['openpilot.system.ui.widgets'] = widgets_mod

import preview_screensaver as ps

ps.capture_screenshot('comma4', {str(out_png)!r}, anim_time=0.5)
assert len(state['live_images']) == 0
assert len(state['live_textures']) == 0

data = open({str(out_png)!r}, 'rb').read()
assert data[:8] == b'\\x89PNG\\r\\n\\x1a\\n'
ihdr_len = struct.unpack('>I', data[8:12])[0]
assert data[12:16] == b'IHDR' and ihdr_len == 13
w, h, bit_depth, color_type = struct.unpack('>IIBB', data[16:26])
assert (w, h, bit_depth, color_type) == (536, 240, 8, 6)

# Walk PNG chunks to verify IDAT decompresses to exact scanline size and IEND terminates stream.
pos = 8
idat = bytearray()
seen_iend = False
while pos < len(data):
  length = struct.unpack('>I', data[pos:pos + 4])[0]
  ctype = data[pos + 4:pos + 8]
  cdata = data[pos + 8:pos + 8 + length]
  pos += 12 + length
  if ctype == b'IDAT':
    idat.extend(cdata)
  elif ctype == b'IEND':
    seen_iend = True
assert seen_iend
raw = zlib.decompress(bytes(idat))
assert len(raw) == h * (1 + w * 4)
print('OK')
"""
  res = _run_subprocess(code)
  assert res.returncode == 0, res.stdout + res.stderr
  assert "OK" in res.stdout
