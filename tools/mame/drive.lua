-- POKE="hexaddr=hexbyte@from-to" writes a byte every frame in that range
-- PLAN="frame:Button:hold,..." SHOTS="from-to/step,..." ; prints frame and master PC at each shot
local n,held=0,{}
local P=manager.machine.ioport.ports
local function field(b) local p=P[":ctrl1:joypad:JOY"]; return p.fields["P1 "..b] or p.fields[b] end
local ev,sh={},{}
for f,b,h in (os.getenv("PLAN") or ""):gmatch("(%d+):(%w+):?(%d*)") do ev[#ev+1]={tonumber(f),b,tonumber(h) or 6} end
for a,b,s in (os.getenv("SHOTS") or ""):gmatch("(%d+)%-(%d+)/(%d+)") do sh[#sh+1]={tonumber(a),tonumber(b),tonumber(s)} end
local pk={}
for a,v,x,y in (os.getenv("POKE") or ""):gmatch("(%x+)=(%x+)@(%d+)%-(%d+)") do pk[#pk+1]={tonumber(a,16),tonumber(v,16),tonumber(x),tonumber(y)} end
local mem=manager.machine.devices[":maincpu"].spaces["program"]
emu.register_frame_done(function()
  n=n+1
  for _,p in ipairs(pk) do if n>=p[3] and n<=p[4] then mem:write_u8(p[1],p[2]) end end
  for _,e in ipairs(ev) do
    if n==e[1] then field(e[2]):set_value(1) elseif n==e[1]+e[3] then field(e[2]):set_value(0) end
  end
  for _,s in ipairs(sh) do if n>=s[1] and n<=s[2] and (n-s[1])%s[3]==0 then
    manager.machine.video:snapshot(); print("shot",n,string.format("%08x",manager.machine.devices[":maincpu"].state["PC"].value)); break end end
end)
