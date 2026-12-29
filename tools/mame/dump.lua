-- DUMP="frame,frame" writes work RAM high to ram_ID_FRAME.bin; otherwise like drive.lua
dofile("../../../tools/mame/drive.lua"); local k=0; local w={}
for f in (os.getenv("DUMP") or ""):gmatch("%d+") do w[tonumber(f)]=true end
emu.register_frame_done(function() k=k+1; if w[k] then local m=manager.machine.devices[":maincpu"].spaces["program"]
 local h=io.open("ram_"..os.getenv("ID").."_"..k..".bin","wb"); h:write(m:read_range(0x06000000,0x060fffff,8)); h:close(); print("dump",k) end end)
