# SPDX-License-Identifier: GPL-3.0-or-later
"""Drives the real window against the fake fprintd. Start it with `make test`."""
import sys,os,time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.dont_write_bytecode=True
assert os.environ.get("FINGERPRINT_SETTINGS_TEST"),"run this with: make test"
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec,spec_from_loader
l=SourceFileLoader("fs",os.path.join(HERE,"..","fingerprint-settings")); fs=module_from_spec(spec_from_loader("fs",l)); l.exec_module(fs)
from gi.repository import Gio,GLib,Gtk,Gdk,Graphene
import fake_fprintd as fake
addr=os.environ["DBUS_SESSION_BUS_ADDRESS"]
fbus=Gio.DBusConnection.new_for_address_sync(addr,Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT|Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,None,None)
fake.start(fbus); app=fs.App(); app.register(None); app.activate()
w=app.get_active_window(); ctx=GLib.MainContext.default(); OUT=os.environ.get("SCREENSHOT_DIR")
def until(f,what,t=8):
    e=time.time()+t
    while not f():
        while ctx.pending(): ctx.iteration(False)
        time.sleep(.005)
        if time.time()>e:
            d=w.get_visible_dialog(); print("TIMEOUT",what,"| dialog:",d and (d.page.get_title(),d.page.get_description(),d.bar.get_fraction(),d.events,d.waiter),"| calls:",fake.S["log"]); sys.exit(1)
def wait(s):
    e=time.time()+s
    while time.time()<e:
        while ctx.pending(): ctx.iteration(False)
        time.sleep(.005)
def shot(n):
    if not OUT: return
    wait(.5); p=Gtk.WidgetPaintable.new(w); W,H=w.get_width(),w.get_height(); s=Gtk.Snapshot(); p.snapshot(s,W,H)
    node=s.to_node(); w.get_native().get_renderer().render_texture(node,Graphene.Rect().init(0,0,W,H)).save_to_png(f"{OUT}/{n}.png")
titles=lambda:[r.get_title() for r in w.rows]
S=fake.S; dlg=lambda:w.get_visible_dialog()
until(lambda:titles()==["Right index finger"],"initial list"); shot("main"); print("ok list")
w.choice.set_selected(w.available.index("left-index-finger")); w.add_button.emit("clicked")
until(lambda:dlg() and dlg().bar.get_fraction()>.3,"progress"); shot("enroll")
until(lambda:dlg().finished,"enroll end"); d=dlg(); assert d.page.get_title()=="Fingerprint added",d.page.get_title()
until(lambda:len(titles())==2,"list refresh"); assert not S["claimed"]; assert "left-index-finger" not in w.available
d.on_button(); wait(.4); print("ok enroll, reader released")
for mode,exp in(("ok","Recognised"),("wrong","Not recognised")):
    S["mode"]=mode; w.test_button.emit("clicked"); until(lambda:dlg() and dlg().finished,"verify"); assert dlg().page.get_title()==exp; assert not S["claimed"]; shot("verify-"+mode); dlg().on_button(); wait(.4)
print("ok verify match / no match")
S["mode"]="hang"; w.add_button.emit("clicked"); until(lambda:dlg() and dlg().page.get_title()=="Touch the sensor","hang"); dlg().on_button(); until(lambda:dlg() is None,"cancel closes"); assert not S["claimed"] and S["log"][-3:-1].count("Release")+("EnrollStop" in S["log"][-5:])>=1; print("ok cancel, reader released",S["log"][-5:])
S["mode"]="denied"; w.add_button.emit("clicked"); until(lambda:dlg() and dlg().finished,"denied"); assert dlg().page.get_description()=="Permission was not given.",dlg().page.get_description(); assert not S["claimed"]; dlg().on_button(); wait(.4); print("ok permission denied")
S["mode"]="ok"; S["claimed"]=True; w.test_button.emit("clicked"); until(lambda:dlg() and dlg().finished,"busy"); assert "busy" in dlg().page.get_description(); dlg().on_button(); S["claimed"]=False; wait(.4); print("ok busy")
w.confirm_remove("left-index-finger"); wait(.3); shot("remove"); dlg().emit("response","cancel"); dlg().force_close(); wait(.4); assert len(S["prints"])==2; print("ok remove cancelled")
for f in("left-index-finger","right-index-finger"): fs.run(w.remove_finger(f)); until(lambda:f not in S["prints"] and w.enrolled.get_sensitive(),"remove"); assert not S["claimed"]
until(lambda:titles()==["No fingerprints added yet"],"empty"); assert not w.test_button.get_sensitive(); shot("empty"); print("ok remove all / empty state")
print("ALL PASSED")
