# דקה רלוונטית 02: מדד נובמבר ירד ב-0.2% (הלמ״ס, 15.12.2026). טקסט של דוד, 22.12.2026.
import os
_R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
RAW='/tmp/raw/dr02-a.mp4'    # A = front, look bcfe3115 (also the voice source)
RAW_B='/tmp/raw/dr02-b.mp4'  # B = side, look ca3506b9, lip-synced to social/heygen/audio/dr02-voice.mp3
WORDS=f'{_R}/heygen/words/dr02-a.json'

SCRIPT="""יש לכם משכנתה צמודה למדד?
אז יש חדשות טובות. מדד המחירים לצרכן של נובמבר ירד בשתי עשיריות האחוז. זו ירידה שלישית ברציפות.
מה זה אומר? החלק הצמוד של המשכנתה שלכם ירד מעט החודש. כן כן, זה יכול לקרות.
אבל רגע לפני שחוגגים. בשנה האחרונה המדד עלה באחוז וארבע עשיריות, והחוב הצמוד עלה איתו.
ופה החלק שלא מספרים לכם: מדד שיורד לא אומר שהריבית תרד.
בארבעה בינואר בנק ישראל יחליט על הריבית, ולא צופים הורדה בריבית. יש שאפילו צופים שהיא תישאר כמו שהיא עד סוף אלפיים עשרים ושבע.
אז אם בניתם על פריים שיירד מהר, תבדקו שאתם יכולים לעמוד בהחזר גם אם הוא נשאר במקום לתקופה הקרובה.
מוזמנים לעקוב לחדשות נוספות מעולם הנדל״ן."""

CAPS=[
 ("יש לכם משכנתה\n*צמודה למדד?*", "יש", "צמודה", "hook"),
 ("אז יש *חדשות טובות*.", "אז", "חדשות", ""),
 ("מדד המחירים לצרכן של נובמבר", "מדד", None, ""),
 ("ירד\n*בשתי עשיריות האחוז*.", "ירד", "בשתי", ""),
 ("זו\n*ירידה שלישית ברציפות*.", "זו", "ירידה", ""),
 ("מה זה אומר?", "מה", None, ""),
 ("החלק הצמוד של המשכנתה שלכם", "החלק", None, ""),
 ("*ירד מעט החודש*.", "ירד#2", "ירד#2", ""),
 ("כן כן, *זה יכול לקרות*.", "כן", "זה#2", ""),
 ("אבל רגע לפני שחוגגים.", "אבל", None, ""),
 ("בשנה האחרונה\nהמדד *עלה ב-1.4%*,", "בשנה", "עלה", ""),
 ("והחוב הצמוד *עלה איתו*.", "והחוב", "עלה#2", ""),
 ("ופה החלק *שלא מספרים לכם*:", "ופה", "שלא", ""),
 ("מדד שיורד\n*לא אומר שהריבית תרד*.", "מדד#2", "לא", ""),
 ("ב-4 בינואר בנק ישראל\nיחליט על הריבית,", "בארבעה", None, ""),
 ("*ולא צופים הורדה* בריבית.", "ולא", "ולא", ""),
 ("יש שאפילו צופים שהיא\nתישאר כמו שהיא *עד סוף 2027*.", "יש#3", "עד", ""),
 ("אז אם בניתם על\n*פריים שיירד מהר*,", "אז#2", "פריים", ""),
 ("תבדקו שאתם יכולים *לעמוד בהחזר*", "תבדקו", "לעמוד", ""),
 ("גם אם הוא נשאר במקום\nלתקופה הקרובה.", "גם", None, ""),
 ("מוזמנים לעקוב\n*לחדשות נוספות מעולם הנדל״ן*.", "מוזמנים", "לחדשות", ""),
]

N='#0F2A47'; TQ='#0C7268'
def head(src,date): return (f'<div style="display:flex;justify-content:space-between;align-items:center;gap:20px;border-bottom:4px solid {N};padding-bottom:16px">'
                            f'<span style="font-size:36px;font-weight:700">{src}</span><span style="font-size:36px;font-weight:700;color:{TQ}">{date}</span></div>')
def big(num,text): return (f'<div style="display:flex;align-items:center;gap:28px;margin-top:18px"><span class="hl" style="font-weight:700;font-size:140px;line-height:1.1;direction:ltr;unicode-bidi:isolate">{num}</span>'
                           f'<span style="font-weight:700;font-size:44px;line-height:1.3">{text}</span></div>')

CPI=f'<div class="paper" style="padding:28px 36px 56px">{head("הלמ״ס · מדד המחירים לצרכן","15.12.2026")}{big("−0.2%","נובמבר 2026. ירידה שלישית ברציפות")}</div>'
YEAR=f'<div class="paper" style="padding:28px 36px 56px">{head("הלמ״ס · 12 החודשים האחרונים","נובמבר 2026")}{big("+1.4%","והחוב הצמוד עלה איתו")}</div>'
RATE=(f'<div class="paper" style="padding:28px 36px 56px">{head("בנק ישראל · החלטת ריבית","4.1.2027")}'
      '<div style="display:flex;justify-content:space-around;margin-top:18px;text-align:center">'
      '<div><div style="font-weight:700;font-size:96px;direction:ltr;line-height:1.1">3.25%</div><div style="font-weight:600;font-size:36px">ריבית בנק ישראל</div></div>'
      '<div><div style="font-weight:700;font-size:96px;direction:ltr;line-height:1.1">4.75%</div><div style="font-weight:600;font-size:36px">פריים</div></div></div>'
      '<div style="font-weight:700;font-size:42px;margin-top:18px;text-align:center">התחזית: <span class="hl">בלי הורדה</span></div></div>')
def box(on): return (f'<span style="flex:none;width:44px;height:44px;border:4px solid {N};border-radius:6px;box-sizing:border-box;margin-top:8px;display:flex;align-items:center;justify-content:center;'
                     f'color:{TQ};font-size:46px;font-weight:700;line-height:1">{"✓" if on else ""}</span>')
def check(on): return (f'<div class="paper" style="padding:28px 36px 56px"><div style="font-weight:700;font-size:44px;border-bottom:4px solid {N};padding-bottom:16px">לפני שבונים על הורדת ריבית</div>'
                       f'<div style="display:flex;gap:20px;align-items:flex-start;margin-top:24px">{box(on)}<span style="font-weight:600;font-size:40px;line-height:1.4;text-wrap:balance">ההחזר נוח לכם גם אם הפריים נשאר 4.75%?</span></div></div>')

# (html, start, end, top, [(anchor, variant_html)], rotation)
SLIDES=[
 (CPI, "מדד", "מה", 860, [], -1.4),
 (YEAR, "בשנה", "ופה", 860, [], 1.2),
 (RATE, "בארבעה", "אז#2", 840, [], -1.0),
 (check(False), "תבדקו", "מוזמנים", 880, [("גם", check(True))], 1.0),
]

# camera: A = front (~78%, every punchline). B = side, set-up lines only. Close-ups only without a slide.
CAM=[(0,1.12,'A'), ("מדד",1.0,'B'), ("ירד",1.0,'A'), ("מה",1.0,'B'), ("החלק",1.14,'A'), ("אבל",1.0,'B'),
     ("בשנה",1.0,'A'), ("ופה",1.2,'A'), ("בארבעה",1.0,'B'), ("ולא",1.0,'A'), ("אז#2",1.12,'A'), ("תבדקו",1.0,'A'), ("מוזמנים",1.12,'A')]
