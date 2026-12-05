import os
import gi
gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
import cairo
gi.require_foreign('cairo')
from gi.repository import Gdk, GLib, Gtk

THEME = "RedStar-MATE"


def menu_item(label, *, check=False, active=False, sensitive=True):
    item = Gtk.CheckMenuItem(label=label) if check else Gtk.MenuItem(label=label)
    if check:
        item.set_active(active)
    item.set_sensitive(sensitive)
    return item


def build_menu():
    menu = Gtk.Menu()
    menu.append(menu_item("New", check=True, active=True))
    menu.append(menu_item("Open", check=True, active=True))
    menu.append(menu_item("Save", check=True))
    menu.append(menu_item("Save As...", sensitive=False))
    menu.append(Gtk.SeparatorMenuItem())
    menu.append(menu_item("Close"))
    menu.show_all()
    return menu


Gtk.init_check()
settings = Gtk.Settings.get_default()
settings.set_property("gtk-theme-name", THEME)
settings.set_property("gtk-icon-theme-name", "rss3-oxygen")

if os.environ.get("REDSTAR_FORCE_CSS"):
    provider = Gtk.CssProvider()
    provider.connect("parsing-error", lambda _provider, section, error: print(
        f"CSS error at {section}: {error}"))
    css = os.environ["REDSTAR_FORCE_CSS"]
    provider.load_from_path(css)
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
    print(f"forced CSS: {css}")

window = Gtk.Window(title="RedStar-MATE GTK 3 widget check")
window.set_default_size(920, 600)
window.set_border_width(0)

root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
window.add(root)

menubar = Gtk.MenuBar()
for label in ("File", "Edit", "View", "Search", "Document", "Help"):
    item = Gtk.MenuItem(label=label)
    if label == "View":
        item.set_submenu(build_menu())
        globals()["view_item"] = item
    menubar.append(item)
root.pack_start(menubar, False, False, 0)

toolbar = Gtk.Toolbar()
toolbar.set_icon_size(Gtk.IconSize.LARGE_TOOLBAR)
for stock in (Gtk.STOCK_NEW, Gtk.STOCK_OPEN, Gtk.STOCK_SAVE, Gtk.STOCK_UNDO,
              Gtk.STOCK_REDO, Gtk.STOCK_FIND):
    toolbar.insert(Gtk.ToolButton.new_from_stock(stock), -1)
toolbar.insert(Gtk.SeparatorToolItem(), -1)
toolbar.insert(Gtk.ToolButton.new_from_stock(Gtk.STOCK_PREFERENCES), -1)
root.pack_start(toolbar, False, False, 0)

pathbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
pathbar.set_border_width(7)
back = Gtk.Button(label="Back")
forward = Gtk.Button(label="Forward")
up = Gtk.Button(label="Up")
location = Gtk.Entry()
location.set_text("/root")
location.set_hexpand(True)
pathbar.pack_start(back, False, False, 0)
pathbar.pack_start(forward, False, False, 0)
pathbar.pack_start(up, False, False, 0)
pathbar.pack_start(location, True, True, 0)
root.pack_start(pathbar, False, False, 0)

content = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
content.set_border_width(8)
sidebar = Gtk.TreeView()
store = Gtk.ListStore(str)
for text in ("root", "Desktop", "Documents", "Music", "Pictures"):
    store.append([text])
sidebar.set_model(store)
renderer = Gtk.CellRendererText()
sidebar.append_column(Gtk.TreeViewColumn("Places", renderer, text=0))
sidebar_scroll = Gtk.ScrolledWindow()
sidebar_scroll.set_size_request(180, -1)
sidebar_scroll.add(sidebar)
content.pack_start(sidebar_scroll, False, False, 0)

controls = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
controls.set_border_width(16)
heading = Gtk.Label(label="GTK 3 Clearlooks Glossy reconstruction")
heading.set_xalign(0.0)
controls.pack_start(heading, False, False, 0)

buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
buttons.pack_start(Gtk.Button(label="Normal button"), False, False, 0)
flat = Gtk.Button(label="Flat / toolbar")
flat.get_style_context().add_class("flat")
buttons.pack_start(flat, False, False, 0)
disabled = Gtk.Button(label="Disabled")
disabled.set_sensitive(False)
buttons.pack_start(disabled, False, False, 0)
controls.pack_start(buttons, False, False, 0)

checks = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=18)
check = Gtk.CheckButton(label="Checked")
check.set_active(True)
checks.pack_start(check, False, False, 0)
radio = Gtk.RadioButton(label="Radio")
radio.set_active(True)
checks.pack_start(radio, False, False, 0)
controls.pack_start(checks, False, False, 0)

view = Gtk.TextView()
view.get_buffer().set_text("Text rendering uses the original RSS3 palette.\nThe frame and background layers are separated.")
view_scroller = Gtk.ScrolledWindow()
view_scroller.set_hexpand(True)
view_scroller.set_vexpand(True)
view_scroller.add(view)
controls.pack_start(view_scroller, True, True, 0)
content.pack_start(controls, True, True, 0)
root.pack_start(content, True, True, 0)

status = Gtk.Statusbar()
status.push(1, "Ready")
root.pack_start(status, False, False, 0)

window.connect("destroy", Gtk.main_quit)
window.show_all()

if os.environ.get("REDSTAR_OPEN_MENU"):
    def open_menu():
        view_item.get_submenu().popup_at_widget(
            view_item, Gdk.Gravity.SOUTH_WEST, Gdk.Gravity.NORTH_WEST, None)
        return False
    GLib.timeout_add(750, open_menu)


def dump_style_contexts():
    for label, widget in (("menubar", menubar), ("toolbar", toolbar),
                          ("view-item", view_item),
                          ("normal-button", buttons.get_children()[0]),
                          ("entry", location), ("check", check), ("radio", radio)):
        context = widget.get_style_context()
        print(f"WIDGET {label} type={type(widget).__name__} name={widget.get_name()} "
              f"classes={context.list_classes()} size={widget.get_allocated_width()}x{widget.get_allocated_height()}")
        for state_name, state in (("normal", Gtk.StateFlags.NORMAL),
                                  ("hover", Gtk.StateFlags.PRELIGHT),
                                  ("active", Gtk.StateFlags.ACTIVE)):
            values = []
            for prop in ("color", "background-color", "border-color"):
                try:
                    value = context.get_property(prop, state)
                    values.append(f"{prop}={getattr(value, 'to_string', lambda: value)()}")
                except Exception as error:
                    values.append(f"{prop}=ERR:{error}")
            try:
                border = context.get_border(state)
                values.append(f"border={border.top},{border.right},{border.bottom},{border.left}")
            except Exception as error:
                values.append(f"border=ERR:{error}")
            print(f"STATE {state_name}: {'; '.join(values)}")
        try:
            print(context.to_string(Gtk.StyleContextPrintFlags.NONE))
        except Exception as error:
            print(f"STYLE_TO_STRING_FAILED {error!r}")
    return False


def capture_widgets():
    capture_dir = os.environ.get("REDSTAR_CAPTURE_DIR")
    if not capture_dir:
        return False
    os.makedirs(capture_dir, exist_ok=True)
    targets = (
        ("menubar", menubar),
        ("toolbar", toolbar),
        ("buttons", buttons),
        ("checks", checks),
        ("statusbar", status),
    )
    for label, widget in targets:
        allocation = widget.get_allocation()
        if allocation.width <= 0 or allocation.height <= 0:
            print(f"CAPTURE_SKIP {label} allocation={allocation.width}x{allocation.height}")
            continue
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, allocation.width, allocation.height)
        context = cairo.Context(surface)
        context.set_source_rgba(0, 0, 0, 0)
        context.paint()
        widget.draw(context)
        path = os.path.join(capture_dir, f"{label}.png")
        surface.write_to_png(path)
        print(f"CAPTURE {label} {allocation.width}x{allocation.height} {path}")
    popup = view_item.get_submenu()
    popup_allocation = popup.get_allocation()
    if popup_allocation.width > 0 and popup_allocation.height > 0:
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, popup_allocation.width, popup_allocation.height)
        context = cairo.Context(surface)
        context.set_source_rgba(0, 0, 0, 0)
        context.paint()
        popup.draw(context)
        path = os.path.join(capture_dir, "menu.png")
        surface.write_to_png(path)
        print(f"CAPTURE menu {popup_allocation.width}x{popup_allocation.height} {path}")
    else:
        print(f"CAPTURE_SKIP menu allocation={popup_allocation.width}x{popup_allocation.height}")
    return False


GLib.timeout_add(1000, dump_style_contexts)
GLib.timeout_add(1300, capture_widgets)
Gtk.main()
