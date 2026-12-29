"""Tạc và kết xuất nhân vật của Zero ra web/anh/nv: uv run --locked python dung/tac_nhan_vat.py. Tệp nào có rồi thì bỏ qua, nên muốn làm lại thì xoá tệp đó trước.
Hình khối nằm ở tac_nhan_vat.frag: hàm khoảng cách, đi tia, ba đèn. Chạy qua Vulkan: Direct3D mất bốn phút chỉ để biên dịch bản vẽ, Vulkan mất bảy giây rồi mỗi tấm chưa tới một phần mười giây. Thêm loài, màu, đồ đeo thì khai cả ở web/js/linh-vat/nhan-vat.js và zero/mang/giao_dien.py."""
import base64
import io
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

O = Path(__file__).resolve().parent
RA = O.parent / "web/anh/nv"
CO, CAT = 420, (52, 0, 368, 395)  # cỡ vẽ, và phần giữ lại
MAU_DUNG, TAM_DUNG = ["cam", "kem", "bien", "la", "hong", "tim", "nang", "ngoc"], ["ranh", "xong", "chop", "nghi", "lam", "can", "loi", "khuya"]
LOAI=["ga","meo","gau","cao","tho","cu","rong","may","chuot","trau","ho","ran","ngua","de","khi","cho","heo"]
def x(h): return [int(h[i:i+2],16)/255 for i in (1,3,5)]
MAU={ # lông sáng, lông, lông phụ, vỏ, vỏ đậm, mắt
"cam":("#FFB873","#FF7420","#FFF0DC","#FF8F52","#C93A1C","#A8430F"),"nang":("#FFE7A0","#FFB72E","#FFF4DC","#FFE6BC","#E09A40","#9C5F16"),"la":("#BDEB9A","#55BE66","#EFFFDD","#CBEFB4","#4FA765","#2F9A5A"),"ngoc":("#A9F2E4","#3CC9BC","#E6FFFA","#BDF0E6","#2C9A92","#12938C"),
"bien":("#A8DBFF","#4BA3F0","#EAF6FF","#BFE2FF","#3B80C6","#2272C9"),"tim":("#D9C2FF","#9A74EA","#F6EEFF","#DCCBFF","#6F4DBE","#7A48D8"),"hong":("#FFD0DB","#FF86A4","#FFF1F3","#FFD3DE","#DB5F85","#D8386B"),"kem":("#FFFDF4","#F6DDB4","#FFFCF3","#FFF6E2","#C9A06A","#8A5A2B")}
TAM={"ranh":dict(uMat=0,uMieng=1,uHa=.105,uRong=.15,tay="vin"),"chop":dict(uMat=2,uMieng=1,uHa=.105,uRong=.15,tay="vin"),"nghi":dict(uMat=0,uMieng=1,uHa=.045,uRong=.05,uMayCao=.07,uMay=-.16,uNhin=(.12,.18),uDau=(-.08,.22,.10),tay="cam"),"lam":dict(uMat=0,uMieng=1,uHa=.05,uRong=.11,uMayCao=.0,uMay=-.05,uNhin=(0,-.24),uDau=(.17,0,0),tay="go"),
"can":dict(uMat=4,uMieng=1,uHa=.115,uRong=.085,uMayCao=.10,uMay=0,uTai=-.10,uDau=(0,-.08,-.07),tay="vay"),"xong":dict(uMat=1,uMieng=2,uHa=.185,uRong=.225,uMa=1,uTai=-.12,uDau=(-.10,0,0),tay="gio"),"loi":dict(uMat=5,uMieng=4,uHa=0,uMayCao=.03,uMay=-.75,uTai=.42,uDau=(.10,0,.06),tay="ma"),"khuya":dict(uMat=2,uMieng=0,uHa=0,uTai=.22,uDau=(.12,0,.12),tay="vin")}
TAY={"vin":((-.56,-.44,.92),(.56,-.44,.92)),"cam":((-.56,-.44,.92),(.27,-.40,1.02)),"go":((-.32,-.42,1.05),(.32,-.42,1.05)),"vay":((-.56,-.44,.92),(1.20,.34,.40)),"gio":((-1.20,.36,.34),(1.20,.36,.34)),"ma":((-.70,-.16,.84),(.70,-.16,.84))}
DEO={"khong":0,"kinh":1,"tai_nghe":2,"no":3,"mu":4,"hoa":5,"non_la":6,"dau_bep":7,"bao_ho":8,"kinh_ram":9,"vuong_mien":10,"tot_nghiep":11}
VO=["tron","sao","soc","hoa","tim","song","trong_dong"]
MON=["khong","lap_top","may_tinh","ca_phe","sach","ong_nghe","dan","bong","cay","may_anh","dao","co_le","to_pho","chao","mic"]
def so(loai,mau,tam="ranh",deo="khong",chi=0,vo="tron",mon="khong"): # chi: 0 cả con, 1 chỉ đồ đeo, 2 chỉ hoa văn vỏ, 3 chỉ món bên cạnh
    a,b,c,v,v2,m=map(x,MAU[mau]); t=dict(uHa=0,uRong=.1,uTai=0,uMay=0,uMayCao=-1,uMa=0,uNhin=(0,0),uDau=(0,0,0))|TAM[tam]; T=TAY[t.pop("tay")]
    if loai=="kem": pass
    return {"i":{"uLoai":LOAI.index(loai),"uMat":t.pop("uMat"),"uMieng":t.pop("uMieng"),"uDeo":DEO[deo],"uChiDo":chi,"uVo":VO.index(vo),"uMon":MON.index(mon)},"f":{k:t[k] for k in("uHa","uRong","uTai","uMay","uMayCao","uMa")},"v3":{"uTayT":T[0],"uTayP":T[1],"uDau":t["uDau"],"cA":a,"cB":b,"cC":c,"cVo":v,"cVo2":v2,"cMat":m},"v2":{"uNhin":t["uNhin"]}}
JS="""async ([frag,ds,co,aa])=>{const c=new OffscreenCanvas(co,co),g=c.getContext('webgl2',{alpha:true,premultipliedAlpha:false,preserveDrawingBuffer:true});const dbg=g.getExtension('WEBGL_debug_renderer_info');
const S=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw new Error(g.getShaderInfoLog(o));return o};const P=g.createProgram();g.attachShader(P,S(g.VERTEX_SHADER,'#version 300 es\\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}'));g.attachShader(P,S(g.FRAGMENT_SHADER,frag));g.linkProgram(P);if(!g.getProgramParameter(P,g.LINK_STATUS))throw new Error(g.getProgramInfoLog(P));g.useProgram(P);const U=n=>g.getUniformLocation(P,n);const ra=[];g.uniform2f(U('uCo'),co,co);
for(const d of ds){for(const k in d.i)g.uniform1i(U(k),d.i[k]);for(const k in d.f)g.uniform1f(U(k),d.f[k]);for(const k in d.v3)g.uniform3fv(U(k),d.v3[k]);for(const k in d.v2)g.uniform2fv(U(k),d.v2[k]);const T=new Float32Array(co*co*4),b=new Uint8Array(co*co*4);
for(let y=0;y<aa;y++)for(let x=0;x<aa;x++){g.uniform2f(U('uLech'),(x+.5)/aa-.5,(y+.5)/aa-.5);const n=4;g.enable(g.SCISSOR_TEST);for(let s=0;s<n;s++){g.scissor(0,s*co/n,co,co/n);g.drawArrays(g.TRIANGLES,0,3);g.finish();}g.readPixels(0,0,co,co,g.RGBA,g.UNSIGNED_BYTE,b);for(let i=0;i<T.length;i+=4){const A=b[i+3]/255;T[i]+=b[i]*A;T[i+1]+=b[i+1]*A;T[i+2]+=b[i+2]*A;T[i+3]+=A;}}
const o=new ImageData(co,co);for(let y=0;y<co;y++)for(let x=0;x<co;x++){const i=(y*co+x)*4,j=((co-1-y)*co+x)*4,A=T[i+3]||1;o.data[j]=T[i]/A;o.data[j+1]=T[i+1]/A;o.data[j+2]=T[i+2]/A;o.data[j+3]=T[i+3]/(aa*aa)*255;}
const k=new OffscreenCanvas(co,co);k.getContext('2d').putImageData(o,0,0);const bl=await k.convertToBlob({type:'image/png'});const u=new Uint8Array(await bl.arrayBuffer());let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));ra.push(btoa(s));}
return [dbg?g.getParameter(dbg.UNMASKED_RENDERER_WEBGL):'?',ra]}"""


def main() -> None:
    RA.mkdir(parents=True, exist_ok=True)
    het = [(f"{lo}-{m}-{t}", so(lo, m, t)) for t in TAM_DUNG for m in MAU_DUNG for lo in LOAI] + [(f"{lo}-{d}-{t}", so(lo, "kem", t, d, 1)) for d in list(DEO)[1:] for t in TAM_DUNG if t != "chop" for lo in LOAI] \
        + [(f"vo-{v}-{t}", so("ga", "kem", t, chi=2, vo=v)) for v in VO[1:] for t in TAM_DUNG if t != "chop"] + [(f"mon-{k}", so("ga", "kem", chi=3, mon=k)) for k in MON[1:]]
    con, dau = [x for x in het if not (RA / f"{x[0]}.webp").exists()], time.time()
    with sync_playwright() as p, ThreadPoolExecutor(8) as nen:
        b = p.chromium.launch(channel="msedge", args=["--enable-gpu", "--ignore-gpu-blocklist", "--force_high_performance_gpu", "--use-angle=vulkan", "--enable-features=Vulkan"])
        g = b.new_page()
        g.goto("about:blank")
        for i in range(0, len(con), 24):
            nhom = con[i:i + 24]
            _, ra = g.evaluate(JS, [(O / "tac_nhan_vat.frag").read_text("utf-8"), [x[1] for x in nhom], CO, 2])
            list(nen.map(lambda x: Image.open(io.BytesIO(base64.b64decode(x[1]))).crop(CAT).save(RA / f"{x[0][0]}.webp", quality=82, method=6), zip(nhom, ra)))
            print(f"{i + len(nhom)}/{len(con)}, {time.time() - dau:.0f} giây", flush=True)
        b.close()


if __name__ == "__main__":
    main()
