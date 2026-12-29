-- Unattended run: PLAN/POKE as in drive.lua, then the bot from frame BOT. Snapshots every 300 frames in play,
-- every 60 frames while no fighter is active (titles, results, menus). auto_ID.csv lists every snapshot.
dofile("../../../tools/mame/drive.lua"); dofile("../../../tools/mame/bot.lua")
local B=tonumber(os.getenv("BOT")); local P=manager.machine.ioport.ports[":ctrl1:joypad:JOY"].fields
local function field(b) return P["P1 "..b] or P[b] end
local mem=manager.machine.devices[":maincpu"].spaces["program"]
local h=io.open("auto_"..os.getenv("ID")..".csv","w"); local n,idle,shot=0,0,0
bot_start({"bot","0",os.getenv("STYLE") or "2"})
emu.register_frame_done(function()
  n=n+1; if n<B then return end
  local live=mem:read_u16(0x060a0020)>=0xe000 and mem:read_i16(0x060a00ca)>0
  idle=live and 0 or idle+1
  if idle<200 then local ok,e=pcall(bot,n,field,mem); if not ok then print(e) end
  else bot_release(field); local t=idle%90; field("Start"):set_value((t<5) and 1 or 0) end
  if n%((idle>20) and 60 or 300)==0 then manager.machine.video:snapshot()
    h:write(shot..","..n..","..idle..","..string.format("%d",mem:read_u8(0x0609086c))..","..bot_status.."\n"); h:flush(); shot=shot+1 end
end)
