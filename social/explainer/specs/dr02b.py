# דקה רלוונטית 02b: מדד נובמבר, גרסת ההוק החדש (22.12.2026).
import os
_R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
RAW='/tmp/raw/dr02b-a.mp4'    # A = front, look bcfe3115 (also the voice source)
RAW_B='/tmp/raw/dr02b-b.mp4'  # B = side, look ca3506b9, lip-synced to social/heygen/audio/dr02b-voice.mp3
WORDS=f'{_R}/heygen/words/dr02b-a.json'

SCRIPT="""המשכנתה שלכם ירדה החודש. תיהנו מזה, זה לא קורה הרבה.
מדד המחירים לצרכן של נובמבר ירד בשתי עשיריות האחוז. ירידה שלישית ברציפות. מי שיש לו מסלול צמוד, ראה את החוב קטן מעט.
אבל בתמונה הגדולה: בשנה האחרונה המדד עלה באחוז וארבע עשיריות. על כל מאה אלף שקל צמודים, החוב גדל בכאלף ארבע מאות שקל, והחודש ירד בכמאתיים. הבנקים, אגב, לא שולחים הודעה על אף אחד מהם.
והחלק שפחות מדברים עליו: מדד שיורד לא אומר שהריבית תרד.
בארבעה בינואר בנק ישראל יחליט על הריבית, והתחזיות: בלי הורדה. יש אפילו מי שצופה שהיא תישאר כך עד סוף אלפיים עשרים ושבע.
המדד ירד. הפריים נשאר לשבת.
אז אם בניתם על הורדה קרובה, תבדקו שאתם עומדים בהחזר גם אם היא לא תגיע.
אני ממשיך לעקוב אחרי הריבית. תעקבו גם אתם."""

CAPS=[
 ("המשכנתה שלכם\n*ירדה החודש*.", "המשכנתה", "ירדה", "hook"),
 ("תיהנו מזה, *זה לא קורה הרבה*.", "תיהנו", "זה", ""),
 ("מדד המחירים לצרכן של נובמבר", "מדד", None, ""),
 ("ירד\n*בשתי עשיריות האחוז*.", "ירד", "בשתי", ""),
 ("*ירידה שלישית ברציפות*.", "ירידה", "ירידה", ""),
 ("מי שיש לו מסלול צמוד,\nראה את החוב *קטן מעט*.", "מי", "קטן", ""),
 ("אבל בתמונה הגדולה:", "אבל", None, ""),
 ("בשנה האחרונה\nהמדד *עלה ב-1.4%*.", "בשנה", "עלה", ""),
 ("על כל 100 אלף ש״ח צמודים,\nהחוב *גדל בכ-1,400 ש״ח*,", "על", "גדל", ""),
 ("והחודש *ירד בכ-200*.", "והחודש", "ירד#2", ""),
 ("הבנקים, אגב, *לא שולחים הודעה*\nעל אף אחד מהם.", "הבנקים", "לא#2", ""),
 ("והחלק *שפחות מדברים עליו*:", "והחלק", "שפחות", ""),
 ("מדד שיורד\n*לא אומר שהריבית תרד*.", "מדד#2", "לא#3", ""),
 ("ב-4 בינואר בנק ישראל\nיחליט על הריבית,", "בארבעה", None, ""),
 ("והתחזיות: *בלי הורדה*.", "והתחזיות", "בלי", ""),
 ("יש אפילו מי שצופה שהיא\nתישאר כך *עד סוף 2027*.", "יש", "עד", ""),
 ("המדד ירד.\n*הפריים נשאר לשבת*.", "המדד#2", "הפריים", ""),
 ("אז אם בניתם על הורדה קרובה,", "אז", None, ""),
 ("תבדקו שאתם *עומדים בהחזר*\nגם אם היא לא תגיע.", "תבדקו", "עומדים", ""),
 ("אני ממשיך לעקוב אחרי הריבית.\n*תעקבו גם אתם*.", "אני", "תעקבו", ""),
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
 (CPI, "מדד", "אבל", 860, [], -1.4),
 (YEAR, "בשנה", "הבנקים", 860, [], 1.2),
 (RATE, "בארבעה", "המדד#2", 840, [], -1.0),
 (check(False), "תבדקו", "אני", 880, [("גם", check(True))], 1.0),
]

# camera: A = front (~78%, every punchline). B = side, set-up lines only. Close-ups only without a slide.
CAM=[(0,1.12,'A'), ("מדד",1.0,'B'), ("ירד",1.0,'A'), ("מי",1.0,'B'), ("אבל",1.0,'A'), ("הבנקים",1.14,'A'),
     ("והחלק",1.2,'A'), ("בארבעה",1.0,'B'), ("והתחזיות",1.0,'A'), ("המדד#2",1.15,'A'), ("אז",1.0,'B'), ("תבדקו",1.0,'A'), ("אני",1.12,'A')]
