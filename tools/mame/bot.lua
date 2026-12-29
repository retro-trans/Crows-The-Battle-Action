-- Fighter bot: reads positions/health, only presses buttons. "bot N [STYLE] [PAD]". Records: 060a0020 + 0x160*n
-- (0 = 1P, 1 = 2P); +0 flags, +4 X, +0xc depth, +0xaa health.
local cur={}; local style,pad=1,1; local face=1; local lastn=0; local stuck=0; local lx=0
bot_status=""
manager.machine.video.throttled=false; manager.machine.video.throttle_rate=100; print("throttled",manager.machine.video.throttled)
function bot_start(w) style=tonumber(w[3]) or 1; pad=tonumber(w[4]) or 1 end
local function key(b) return pad==2 and "2"..b or b end
function bot_release(field) for b in pairs(cur) do field(key(b)):set_value(0) end cur={} end
local function set(field,want) for b in pairs(cur) do if not want[b] then field(key(b)):set_value(0); cur[b]=nil end end
  for b in pairs(want) do if not cur[b] then field(key(b)):set_value(1); cur[b]=true end end end
local BASE=0x060a0020
local function rec(mem,i) local a=BASE+0x160*i; return {i=i,f=mem:read_u16(a),k=mem:read_u16(a+2),x=mem:read_i16(a+4),y=mem:read_i16(a+0xc),hp=mem:read_i16(a+0xaa),s=mem:read_u16(a+0x6a)} end
function bot(n,field,mem)
  local w={}; local p=rec(mem,pad-1); local best,bd; local l,r=0,0; local es=""
  for i=2,14 do local e=rec(mem,i)
    if e.f>=0xe000 and e.hp>0 then local dx,dy=e.x-p.x,e.y-p.y; local d=math.abs(dx)+2*math.abs(dy)
      es=es..string.format(" %d:%04x%04x,%d,%d,%d",i,e.f,e.k,e.x,e.y,e.hp)
      if math.abs(dx)<60 and math.abs(dy)<14 then if dx<0 then l=l+1 else r=r+1 end end
      if not bd or d<bd then best,bd=e,d end end end
  if best then
    local dx,dy=best.x-p.x,best.y-p.y; local ax,ay=math.abs(dx),math.abs(dy); local dir=dx<0 and "Left" or "Right"
    if l>0 and r>0 and n%50<30 then                       -- surrounded: jump out
      if n%50<4 then w.C=true end; w[n%100<50 and "Right" or "Left"]=true
      if n%50>14 and n%50<20 then w.B=true end
    elseif ax<46 and ay<=9 then                            -- in reach: combo, face target now and then
      local t=n%40
      if style==1 then if t<10 then w[dir]=true else w.L=t%6<3 or nil end
      elseif style==2 then w[dir]=true; w.A=n%8<4 or nil
      elseif style==3 then if t<8 then w[dir]=true else w.A=n%8<4 or nil end
      else w[dir]=t<12 or nil; w.B=t>=6 and n%10<5 or nil end
    else
      if ay>6 then w[dy<0 and "Down" or "Up"]=true end
      if ax>40 then w[dir]=true elseif ay>6 and ax<24 then w[dx<0 and "Right" or "Left"]=true end
    end
  else w.Right=true; if n%200<20 then w.Up=true elseif n%200>180 then w.Down=true end end
  set(field,w); bot_status=string.format("hp %d x %d y %d |%s",p.hp,p.x,p.y,es)
end
