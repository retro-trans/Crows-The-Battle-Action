-- Unattended run: PLAN/POKE as in drive.lua, then the bot from frame BOT. Snapshots every 300 frames in play,
-- every 60 frames while no fighter is active (titles, results, menus). auto_ID.csv lists every snapshot.
dofile("../../../tools/mame/drive.lua"); dofile("../../../tools/mame/bot.lua")
local B=tonumber(os.getenv("BOT")); local P=manager.machine.ioport.ports[":ctrl1:joypad:JOY"].fields
local function field(b) return P["P1 "..b] or P[b] end
local mem=manager.machine.devices[":maincpu"].spaces["program"]
local h=io.open("auto_"..os.getenv("ID")..".csv","w"); local n,idle,shot,stale,lk=0,0,0,0,""
bot_start({"bot","0",os.getenv("STYLE") or "2"})
emu.register_frame_done(function()
  n=n+1; if n<B then return end
  local live=mem:read_u16(0x060a0020)>=0xe000 and mem:read_i16(0x060a00ca)>0
  idle=live and 0 or idle+1
  -- stale: nobody to fight and the fighter has not moved, so this is a menu between stages
  local k=mem:read_u32(0x060a0024)..","..mem:read_u32(0x060a002c); if k==lk and not bot_status:find("| %d") then stale=stale+1 else stale=0 end lk=k
  if not live then stale=0 end
  if idle<200 and stale<240 then field("Start"):set_value(0); local ok,e=pcall(bot,n,field,mem); if not ok then print(e) end
  else bot_release(field)
    if idle>=200 then field("Start"):set_value((idle%90<5) and 1 or 0)
    else local t=(stale-240)%600; for b,f in pairs({Start=0,Right=300}) do field(b):set_value((t>=f and t<f+5) and 1 or 0) end
      field("Right"):set_value(((t>=300 and t<305) or (t>=340 and t<345)) and 1 or 0)
      field("A"):set_value(((t>=390 and t<395) or (t>=470 and t<475)) and 1 or 0) end end
  if n%((idle>20 or stale>60) and 60 or 300)==0 then manager.machine.video:snapshot()
    h:write(shot..","..n..","..idle..","..string.format("%d",mem:read_u8(0x0609086c))..","..bot_status.."\n"); h:flush(); shot=shot+1 end
end)
