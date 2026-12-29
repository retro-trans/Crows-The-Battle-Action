-- Live control. Reads live_ID/cmd.txt, writes live_ID/ack.txt. Machine is paused between commands. See live.py.
local D="live_"..os.getenv("ID").."/"; local P=manager.machine.ioport.ports
local mem=manager.machine.devices[":maincpu"].spaces["program"]
local n,left,held,seq,q,pokes=0,0,{},"",{},{}
local function field(b) local s=1; if b:sub(1,1)=="2" then s=2; b=b:sub(2) end
  local p=P[":ctrl"..s..":joypad:JOY"]; return p.fields["P"..s.." "..b] or p.fields[b] end
local function release() for _,f in ipairs(held) do f:set_value(0) end held={} end
bot=nil; pcall(dofile,"../../../tools/mame/bot.lua")
local function nextq()
  release()
  while #q>0 do
    local w={}; for x in table.remove(q,1):gmatch("%S+") do w[#w+1]=x end
    if w[1]=="step" then left=tonumber(w[2]); for i=3,#w do local f=field(w[i]); f:set_value(1); held[#held+1]=f end; mode="step"; return true
    elseif w[1]=="bot" then left=tonumber(w[2]); mode="bot"; if bot_start then bot_start(w) end; return true
    elseif w[1]=="shot" then manager.machine.video:snapshot()
    elseif w[1]=="poke" then mem:write_u8(tonumber(w[2],16),tonumber(w[3],16))
    elseif w[1]=="hold" then pokes[tonumber(w[2],16)]=tonumber(w[3],16)
    elseif w[1]=="unhold" then pokes={}
    elseif w[1]=="dump" then local h=io.open(D..w[2]..".bin","wb"); h:write(mem:read_range(0x06000000,0x060fffff,8)); h:close()
    elseif w[1]=="reload" then print(pcall(dofile,"../../../tools/mame/bot.lua"))
    elseif w[1]=="quit" then manager.machine:exit() end
  end
  return false
end
local function ack() local h=io.open(D.."ack.tmp","w"); h:write(seq.." "..n.." "..(bot_status or "")); h:close(); os.remove(D.."ack.txt"); os.rename(D.."ack.tmp",D.."ack.txt") end
manager.machine.video.throttled=false
local busy=true; left=1
emu.register_frame_done(function()
  if not busy then return end
  n=n+1; for a,v in pairs(pokes) do mem:write_u8(a,v) end
  if mode=="bot" and bot then local ok,r=pcall(bot,n,field,mem); if not ok then print(r); left=1 elseif r then left=1 end end
  left=left-1
  if left<=0 then if bot_release then bot_release(field) end
    if not nextq() then busy=false; ack(); emu.pause() end end
end)
emu.register_periodic(function()
  if busy then return end
  local h=io.open(D.."cmd.txt","r"); if not h then return end
  local s=h:read("a"); h:close(); if not s:match("END%s*$") then return end
  os.remove(D.."cmd.txt"); q={}; for l in s:gmatch("[^\r\n]+") do if l:match("^seq ") then seq=l:sub(5) elseif l~="END" then q[#q+1]=l end end
  if nextq() then busy=true; emu.unpause(); manager.machine.video.throttled=false else ack() end
end)
