import pandas as pd
import json
import os

# Sử dụng google.genai theo yêu cầu
# from google import genai
# client = genai.Client(api_key="KEY")

def build_master_pro_quiz():
    excel_file = "tailieu_tagalog.xlsx"
    if not os.path.exists(excel_file): return print("❌ Thiếu file Excel!")

    all_data = {}
    xl = pd.ExcelFile(excel_file)
    for sheet in xl.sheet_names:
        if "chude" in sheet.lower():
            df = pd.read_excel(excel_file, sheet_name=sheet, header=None)
            items = [{"vi": str(r[0]), "ph": str(r[1])} for i, r in df.iterrows() if i > 0 and pd.notna(r[0])]
            if items: all_data[sheet] = items

    json_data = json.dumps(all_data, ensure_ascii=False)

    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Tagalog Discipline Master</title>
        <style>
            body { font-family: 'Lexend', sans-serif; background: #1a1a2e; color: #fff; display: flex; justify-content: center; padding: 20px; }
            .card { background: #16213e; padding: 30px; border-radius: 25px; width: 100%; max-width: 550px; text-align: center; border: 2px solid #0f3460; }
            #timer-bar { width: 100%; height: 8px; background: #0f3460; border-radius: 4px; margin-bottom: 20px; }
            #timer-fill { width: 100%; height: 100%; background: #e94560; transition: width 1s linear; }
            select { width: 100%; padding: 12px; background: #0f3460; color: white; border: none; border-radius: 10px; margin-bottom: 20px; }
            .q-box { font-size: 26px; font-weight: bold; margin: 20px 0; color: #4ecca3; min-height: 80px; }
            input { width: 100%; padding: 18px; border: 2px solid #0f3460; border-radius: 15px; font-size: 20px; text-align: center; background: #1a1a2e; color: white; outline: none; }
            input.must-fix { border-color: #e94560; box-shadow: 0 0 15px rgba(233, 69, 96, 0.4); }
            input.correct { border-color: #4ecca3; background: #1b4332; }
            #fb { margin-top: 15px; font-weight: bold; min-height: 40px; }
            .grade-box { display:none; padding: 20px; border-radius: 20px; background: #0f3460; margin-top: 20px; }
        </style>
    </head>
    <body>
        <div class="card">
            <div id="timer-bar"><div id="timer-fill"></div></div>
            <h2 id="title">🛡️ Tagalog Discipline</h2>
            <select id="sel" onchange="init()"></select>
            <div class="q-box" id="viText">Đang tải...</div>
            <input type="text" id="ans" placeholder="Viết đúng mới được qua..." autocomplete="off">
            <div id="fb"></div>
            <div id="stat" style="margin-top:20px; color: #95a5a6;"></div>
            
            <div id="gradeArea" class="grade-box">
                <h1 id="gradeText"></h1>
                <p id="gradeDetail"></p>
                <button onclick="location.reload()" style="padding:10px 20px; cursor:pointer;">Học lại từ đầu</button>
            </div>
        </div>

        <script>
            const master = JSON_DATA_HERE;
            let list = [], idx = 0, timer, timeLeft = 15;
            let correctFirstTry = 0, isRedo = false;

            const sel = document.getElementById('sel');
            const vi = document.getElementById('viText');
            const ans = document.getElementById('ans');
            const fb = document.getElementById('fb');
            const prog = document.getElementById('timer-fill');

            Object.keys(master).forEach(t => {
                let o = document.createElement('option'); o.value = t; o.innerText = t; sel.appendChild(o);
            });

          
            
            function normalize(s) {
                if (!s) return "";
                return s.toLowerCase()
                        .replace(/[.,?!]/g, "")           // 1. Bỏ dấu câu
                        .replace(/\\bpo\\b|\\bpong\\b/g, "") // 2. Bỏ kính ngữ Tagalog (dùng \\b để định vị từ)
                        .replace(/\\s+/g, " ")             // 3. Gom nhiều khoảng trắng thành 1
                        .trim();                           // 4. Cắt khoảng trắng 2 đầu
            }

            function startTimer() {
                clearInterval(timer); timeLeft = 15; prog.style.width = "100%";
                timer = setInterval(() => {
                    timeLeft--; prog.style.width = (timeLeft/15*100) + "%";
                    if(timeLeft <= 0) { clearInterval(timer); showFailure(); }
                }, 1000);
            }

            function showFailure() {
                isRedo = true;
                ans.classList.add('must-fix');
                fb.innerHTML = "<span style='color:#e94560'>HẾT GIỜ! Bạn phải viết lại câu này:<br>" + list[idx].ph + "</span>";
            }

            function init() {
                list = [...master[sel.value]].sort(() => Math.random() - 0.5);
                idx = 0; correctFirstTry = 0;
                document.getElementById('gradeArea').style.display = "none";
                ans.style.display = "block";
                show();
            }

            function show() {
                if(idx < list.length) {
                    isRedo = false;
                    vi.innerText = list[idx].vi;
                    ans.value = ""; ans.className = ""; fb.innerText = "";
                    document.getElementById('stat').innerText = "Câu: " + (idx+1) + "/" + list.length;
                    ans.focus(); startTimer();
                } else {
                    finish();
                }
            }

            function finish() {
                clearInterval(timer);
                ans.style.display = "none";
                vi.innerText = "KẾT QUẢ CUỐI CÙNG";
                const ratio = (correctFirstTry / list.length) * 100;
                let grade = "";
                if(ratio >= 95) grade = "XUẤT SẮC 🏆";
                else if(ratio >= 80) grade = "GIỎI 🌟";
                else if(ratio >= 65) grade = "KHÁ 👍";
                else if(ratio >= 50) grade = "TRUNG BÌNH 😐";
                else grade = "YẾU ✍️ (Cần cố gắng)";

                document.getElementById('gradeArea').style.display = "block";
                document.getElementById('gradeText').innerText = grade;
                document.getElementById('gradeDetail').innerText = "Bạn đúng ngay lần đầu " + correctFirstTry + "/" + list.length + " câu.";
            }

            ans.addEventListener('keypress', (e) => {
                if(e.key === 'Enter') {
                    if(normalize(ans.value) === normalize(list[idx].ph)) {
                        clearInterval(timer);
                        if(!isRedo) correctFirstTry++;
                        ans.className = "correct";
                        fb.innerHTML = "<span style='color:#4ecca3'>CHÍNH XÁC! </span>";
                        setTimeout(() => { idx++; show(); }, 1000);
                    } else {
                        isRedo = true;
                        ans.classList.add('must-fix');
                        fb.innerHTML = "<span style='color:#e94560'>SAI RỒI! Hãy nhìn và viết lại cho đúng:<br>" + list[idx].ph + "</span>";
                    }
                }
            });
            init();
        </script>
    </body>
    </html>
    """
    
    final_html = html_template.replace("JSON_DATA_HERE", json_data).replace("PRO_GRADE", "True")
    with open("Tagalog_Pro_Trainer.html", "w", encoding="utf-8") as f:
        f.write(final_html)
    print("\n🚀 Đã tạo 'Tagalog_Pro_Trainer.html' với chế độ Kỷ Luật và Chấm Điểm!")

build_master_pro_quiz()