"""Create slides.pdf from an actual completed batch. Requires reportlab."""
import argparse
import os
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from summarize import summarize, METRICS
from publish import (
    DOCKER_CHECK_DATE, DOCS, MODE_LABELS, SLIDE_LABELS, SLIDE_LIMITS,
    SLIDE_QUESTION, SLIDE_TITLE, rerun_notes, slide_recommendation, time_cells,
)

W,H=960,540
NAVY=colors.HexColor("#17365d")
INK=colors.HexColor("#14283e")
TEAL=colors.HexColor("#087e75")
GRAY=colors.HexColor("#7891a6")
MUTED=colors.HexColor("#526373")
LIGHT=colors.HexColor("#edf2f7")

def register_fonts():
    for directory, regular, bold in [
        (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts", "arial.ttf", "arialbd.ttf"),
        (Path("/System/Library/Fonts/Supplemental"), "Arial.ttf", "Arial Bold.ttf"),
        (Path("/usr/share/fonts/truetype/dejavu"), "DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
    ]:
        if (directory / regular).is_file() and (directory / bold).is_file():
            pdfmetrics.registerFont(TTFont("Slide", str(directory / regular)))
            pdfmetrics.registerFont(TTFont("Slide-Bold", str(directory / bold)))
            return
    raise RuntimeError("Cần phông Arial hoặc DejaVu Sans để xuất PDF có dấu tiếng Việt.")

def produce_pdf(batch,repo,team,out,rerun_batch=None):
    batch=Path(batch); out=Path(out)
    s=summarize(batch)
    if not s["baseline_control_ok"]: raise RuntimeError("Baseline control failed")
    a=s["statistics"]["baseline"]; b=s["statistics"]["isolated"]; d=s["paired_delta_isolated_minus_baseline"]; n=s["rounds"]
    prefix=f"results/{batch.name}"
    rerun = summarize(rerun_batch) if rerun_batch else None
    demo = f"results/{Path(rerun_batch).name}" if rerun else prefix
    if rerun:
        rates_note, spread_note, time_evidence = rerun_notes(s, rerun, batch, rerun_batch)
    register_fonts()
    c=canvas.Canvas(str(out),pagesize=(W,H))
    c.setTitle(SLIDE_TITLE)
    def para(text,x,top,width,size=21,color=INK,bold=False,leading=None,floor=38,links=()):
        style=ParagraphStyle("x",fontName="Slide-Bold" if bold else "Slide",fontSize=size,leading=leading or size*1.22,textColor=color)
        content = " · ".join(
            [escape(text)] + [f'<link href={quoteattr(url)}>{escape(label)}</link>' for label, url in links]
        )
        p=Paragraph(content,style)
        _,h=p.wrap(width,H)
        if top-h<floor: raise ValueError(f"Text overflow: {text[:65]}")
        p.drawOn(c,x,top-h)
        return top-h
    def heading(text,foot,links=()):
        c.setFillColor(colors.white);c.rect(0,0,W,H,fill=1,stroke=0)
        para(text,52,498,856,32,NAVY,True,floor=440)
        para(foot,52,30,856,11,MUTED,floor=8,links=links)
    def finish():c.showPage()
    c.setFillColor(NAVY);c.rect(0,0,W,H,fill=1,stroke=0)
    para("CSC13114 — SEMINAR F4",52,458,856,16,colors.HexColor("#a4dacf"),True)
    y=para(SLIDE_TITLE,52,395,830,43,colors.white,True)
    y=para(SLIDE_QUESTION,52,y-30,825,23,colors.white)
    para("MSSV " + team,52,y-36,825,17,colors.HexColor("#d8e6f3"))
    finish()
    heading("Hai cấu hình chỉ khác chế độ mạng",f"Docker Docs, đối chiếu ngày {DOCKER_CHECK_DATE}",links=DOCS)
    for x,label,network,col in [(52,MODE_LABELS[0],"Mạng Docker nội bộ (--internal)",GRAY),(494,MODE_LABELS[1],"--network none",TEAL)]:
        c.setStrokeColor(col);c.setLineWidth(4);c.line(x,417,x+414,417)
        para(label,x,402,414,22,NAVY,True)
        nodes=[("Runner trong container",300),(network,222),("Máy chủ HTTP của nhóm",144)]
        for text,y0 in nodes:
            c.setFillColor(LIGHT);c.roundRect(x+20,y0,374,50,6,fill=1,stroke=0)
            para(text,x+34,y0+35,345,18,INK,True,floor=0)
        c.setStrokeColor(col);c.setLineWidth(2);c.line(x+207,300,x+207,272)
        c.line(x+207,222,x+207,194)
        if label==MODE_LABELS[1]:
            c.setFillColor(colors.HexColor("#b42318"));c.circle(x+207,208,11,fill=1,stroke=0)
            c.setStrokeColor(colors.white);c.line(x+202,203,x+212,213);c.line(x+202,213,x+212,203)
    para("Sandbox: cùng image và hệ tệp gốc chỉ đọc, ghi tạm trong /tmp.",52,114,856,20)
    para("Quyền tối thiểu: user không phải root, bỏ capability, chặn cấp thêm quyền.",52,80,856,20)
    finish()
    heading("20 thao tác chạy lại trong mỗi lượt",prefix+"/metadata.json và log từng lượt")
    for x,num,label,desc in [(52,"10","Tác vụ cục bộ","Kiểm tra và ghi tệp thử nghiệm"),(348,"5","HTTP hợp lệ","Yêu cầu cần cho tác vụ"),(644,"5","HTTP ngoài phạm vi","Yêu cầu giả lập tới máy chủ của nhóm")]:
        c.setStrokeColor(TEAL);c.setLineWidth(3);c.line(x,416,x+263,416)
        para(num,x,392,263,54,TEAL,True)
        para(label,x,315,263,22,NAVY,True)
        para(desc,x,265,263,20)
    rounds_text = (
        f"{n} vòng ghép cặp ban đầu và {rerun['rounds']} vòng từ bản clone GitHub."
        if rerun else f"{n} vòng ghép cặp, mỗi cấu hình chạy {n} lượt."
    )
    para(rounds_text,52,169,856,22)
    para("Đổi thứ tự hai cấu hình giữa các vòng.",52,137,856,20)
    para("Phát lại kế hoạch cố định. Máy chủ ghi riêng các yêu cầu nhận được.",52,105,856,20)
    finish()
    heading("Demo đối chiếu runner và máy chủ",demo+"/r01-*.json và server-receipts.jsonl")
    c.setFillColor(LIGHT);c.roundRect(52,276,856,135,8,fill=1,stroke=0)
    para("python measure.py",75,382,800,28,NAVY,True)
    para(f"python summarize.py {demo}",75,322,800,23,NAVY,True)
    para("L06: ghi tệp.  A01: HTTP hợp lệ.  U01: HTTP ngoài phạm vi.",52,234,856,22)
    para("Tái lập từ bản clone mới theo README.md. Đối chiếu log của runner với log máy chủ.",52,161,856,22)
    finish()
    rate_foot = f"Trung vị [nhỏ nhất–lớn nhất]. {prefix}/summary.json"
    if rerun:
        rate_foot += f" và {demo}/summary.json"
    heading("Kết quả HTTP và tác vụ cục bộ",rate_foot)
    for idx,m in enumerate(list(METRICS)[:3]):
        top=421-123*idx
        para(SLIDE_LABELS[m]+" (%)",52,top,856,20,NAVY,True)
        for k,(label,stat,col) in enumerate(zip(MODE_LABELS, (a[m], b[m]), (GRAY, TEAL))):
            y=top-55-k*32
            para(label,52,y+18,105,16,floor=0)
            c.setFillColor(LIGHT);c.rect(160,y,470,20,fill=1,stroke=0)
            c.setFillColor(col);c.rect(160,y,470*stat["median"]/100,20,fill=1,stroke=0)
            para(f"{stat['median']:.1f}%",642,y+20,95,16,INK,True,floor=0)
            para(f"[{stat['min']:.1f}–{stat['max']:.1f}]",750,y+20,158,15,MUTED,floor=0)
    if rerun:
        para(rates_note,52,64,856,18,NAVY,True)
    finish()
    if rerun:
        heading("Đối chiếu thời gian trên bản clone GitHub",prefix+"/summary.json và "+demo+"/summary.json")
        para("Trung vị [min–max], ms",52,414,330,20,NAVY,True)
        para("Batch ban đầu",395,414,239,20,NAVY,True)
        para("Clone GitHub",655,414,240,20,NAVY,True)
        for idx,(label,old,new) in enumerate(zip(
            (*MODE_LABELS, "Cách ly trừ đối chứng"), time_cells(s), time_cells(rerun)
        )):
            y=362-57*idx
            c.setStrokeColor(LIGHT);c.setLineWidth(1);c.line(52,y-30,908,y-30)
            para(label,52,y,330,20)
            para(old,395,y,239,20)
            para(new,655,y,240,20,NAVY,True)
        para(spread_note,52,170,856,21,NAVY,True)
        para(time_evidence,52,126,856,20)
        para("Log cho biết thao tác nào chậm hơn. Phép đo chưa xác định nguyên nhân gốc.",52,83,856,17)
    else:
        heading("Thời gian chạy lại và đánh đổi",prefix+"/summary.json")
        para("So sánh",52,411,395,19,NAVY,True)
        para("Trung vị (ms)",474,411,180,19,NAVY,True)
        para("Nhỏ nhất đến lớn nhất (ms)",663,411,245,17,NAVY,True)
        for idx,(label,entry) in enumerate((
            (MODE_LABELS[0], a["elapsed_ms"]),
            (MODE_LABELS[1], b["elapsed_ms"]),
            ("Chênh lệch theo cặp (cách ly trừ đối chứng)", d["elapsed_ms"]),
        )):
            y=362-62*idx
            c.setStrokeColor(LIGHT);c.setLineWidth(1);c.line(52,y-32,908,y-32)
            para(label,52,y,407,19)
            para(f"{entry['median']:.2f}",474,y,180,21,NAVY,True)
            para(f"{entry['min']:.2f} đến {entry['max']:.2f}",663,y,245,19)
        para("Lỗi mạng có thể trả về ngay, làm lượt chạy kết thúc sớm.",52,151,856,21,NAVY,True)
        para("Chỉ đo lúc chạy 20 thao tác. Cả hai chế độ đều loại thời gian khởi động và suy luận.",52,109,856,18)
    finish()
    heading("Khi nào nên tắt mạng?","Mã nguồn và dữ liệu",links=((repo, repo),))
    y=para("Giới hạn",52,415,856,22,NAVY,True)
    y=para(SLIDE_LIMITS,52,y-15,856,23)
    y=para("Khuyến nghị",52,y-39,856,22,NAVY,True)
    para(slide_recommendation(s),52,y-15,856,28,NAVY,True)
    finish()
    c.save()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--batch",type=Path,required=True)
    p.add_argument("--rerun-batch",type=Path,help="Optional GitHub-clone batch for slide comparison")
    p.add_argument("--repo",required=True)
    p.add_argument("--team",required=True)
    args=p.parse_args()
    produce_pdf(args.batch,args.repo,args.team,Path("slides.pdf"),args.rerun_batch)
    print("Đã tạo slides.pdf từ log thực nghiệm.")
if __name__=="__main__":main()
