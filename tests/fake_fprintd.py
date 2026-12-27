# SPDX-License-Identifier: GPL-3.0-or-later
"""A minimal in-process fake of fprintd, so no reader or real fingerprints are needed."""
from gi.repository import Gio, GLib
B="net.reactivated.Fprint"
X=f'''<node><interface name="{B}.Manager"><method name="GetDefaultDevice"><arg type="o" direction="out"/></method></interface>
<interface name="{B}.Device"><method name="ListEnrolledFingers"><arg type="s" direction="in"/><arg type="as" direction="out"/></method>
<method name="DeleteEnrolledFinger"><arg type="s" direction="in"/></method><method name="Claim"><arg type="s" direction="in"/></method><method name="Release"/>
<method name="VerifyStart"><arg type="s" direction="in"/></method><method name="VerifyStop"/><method name="EnrollStart"><arg type="s" direction="in"/></method><method name="EnrollStop"/>
<signal name="VerifyStatus"><arg type="s"/><arg type="b"/></signal><signal name="EnrollStatus"><arg type="s"/><arg type="b"/></signal>
<property name="num-enroll-stages" type="i" access="read"/></interface></node>'''
S=dict(prints=["right-index-finger"],claimed=False,mode="ok",log=[],active=None)
def fail(inv,n): inv.return_dbus_error(f"{B}.Error.{n}","fake "+n)
def call(c,snd,path,iface,m,p,inv):
    a=p.unpack(); S["log"].append(m)
    if m=="GetDefaultDevice": return inv.return_value(GLib.Variant("(o)",("/net/reactivated/Fprint/Device/0",)))
    if m=="ListEnrolledFingers":
        return inv.return_value(GLib.Variant("(as)",(S["prints"],))) if S["prints"] else fail(inv,"NoEnrolledPrints")
    if m=="Claim":
        if S["claimed"]: return fail(inv,"AlreadyInUse")
        S["claimed"]=True
    elif not S["claimed"]: return fail(inv,"ClaimDevice")
    if m=="Release": S["claimed"]=False
    if m=="DeleteEnrolledFinger": S["prints"].remove(a[0])
    if m=="EnrollStart" and S["mode"]=="denied": return fail(inv,"PermissionDenied")
    inv.return_value(None)
    def emit(sig,r,d): c.emit_signal(None,path,iface,sig,GLib.Variant("(sb)",(r,d)))
    if m=="EnrollStart":
        S["active"]=a[0]; n=[0]
        def tick():
            if S["active"] is None or S["mode"]=="hang": return False
            n[0]+=1
            if n[0]<=10: emit("EnrollStatus","enroll-stage-passed",False); return True
            S["prints"].append(a[0]); emit("EnrollStatus","enroll-completed",True); return False
        GLib.timeout_add(60,tick)
    if m=="EnrollStop": S["active"]=None
    if m=="VerifyStart": GLib.timeout_add(100,lambda: emit("VerifyStatus","verify-match" if S["mode"]=="ok" else "verify-no-match",True))
def prop(*a): return GLib.Variant("i",10)
def start(bus):
    n=Gio.DBusNodeInfo.new_for_xml(X)
    bus.register_object("/net/reactivated/Fprint/Manager",n.interfaces[0],call,None,None)
    bus.register_object("/net/reactivated/Fprint/Device/0",n.interfaces[1],call,prop,None)
    Gio.bus_own_name_on_connection(bus,B,Gio.BusNameOwnerFlags.NONE,None,None)
