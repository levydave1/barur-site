# דקה רלוונטית 01c (23.12): הוק חדש, קול במהירות 1.2 מ-HeyGen, הוראות תנועה לידיים ומבט לעדשה
import os
_R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
RAW='/tmp/raw/dr01c-a.mp4'      # A = front, look bcfe3115
RAW_B='/tmp/raw/dr01c-b.mp4'    # B = side, look ca3506b9
WORDS=f'{_R}/heygen/words/dr01c-a.json'
SPEED=1.0  # the voice is already at 1.2

SCRIPT="""עשרים שמונים. נשמע כמו מבצע. אז איפה הקאץ'?
בנק ישראל פרסם משהו שנוגע ישירות לכסף שלכם, אז לפני כמה ימים,
ההגבלות על מבצעי המימון של הקבלנים, שהיו אמורות להיגמר בסוף החודש, צפויות להישאר עד סוף אלפיים עשרים ושבע.
למה? כי המבצעים האלה רק מתרחבים. בספטמבר, כמעט חצי מהעסקאות מקבלן כללו הטבת מימון.
ופה החלק שלא מספרים לכם: מבצע כזה מוזיל מעט את הדירה. הוא דוחה את התשלום, ואת הצורך לממן אותו. אך במסירה, תצטרכו לקחת משכנתה בריבית של יום התשלום. לא של היום, וזה סיכון.
אז לפני שחותמים, שתי שאלות. תדעו מתי בדיוק משלמים את רוב הסכום? והאם אתם יכולים לעמוד במצב שהריבית אז תהיה גבוהה יותר?
מוזמנים לעקוב לחדשות נוספות מעולם הנדל״ן."""

CAPS=[
 ("*20/80.* נשמע כמו מבצע.", "עשרים", "עשרים", "hook"),
 ("אז *איפה הקאץ'?*", "אז", "איפה", "hook"),
 ("בנק ישראל פרסם משהו", "בנק", None, ""),
 ("שנוגע ישירות *לכסף שלכם*,", "שנוגע", "לכסף", ""),
 ("אז לפני כמה ימים,", "אז#2", None, ""),
 ("ההגבלות על מבצעי המימון של הקבלנים,", "ההגבלות", None, ""),
 ("שהיו אמורות להיגמר בסוף החודש,", "שהיו", None, ""),
 ("צפויות להישאר *עד סוף 2027*.", "צפויות", "עד", ""),
 ("למה? כי המבצעים האלה *רק מתרחבים*.", "למה", "רק", ""),
 ("בספטמבר, *כמעט חצי* מהעסקאות מקבלן", "בספטמבר", "כמעט", ""),
 ("כללו הטבת מימון.", "כללו", None, ""),
 ("ופה החלק *שלא מספרים לכם*:", "ופה", "שלא", ""),
 ("מבצע כזה *מוזיל מעט*\nאת הדירה.", "מבצע#2", "מוזיל", ""),
 ("הוא *דוחה את התשלום*,", "הוא", "דוחה", ""),
 ("ואת הצורך לממן אותו.", "ואת", None, ""),
 ("אך במסירה, תצטרכו לקחת משכנתה", "אך", None, ""),
 ("*בריבית של יום התשלום*.", "בריבית", "בריבית", ""),
 ("לא של היום, *וזה סיכון*.", "לא", "וזה", ""),
 ("אז לפני שחותמים, *שתי שאלות*.", "אז#3", "שתי", ""),
 ("תדעו מתי בדיוק משלמים *את רוב הסכום*?", "תדעו", "רוב", ""),
 ("והאם אתם יכולים לעמוד במצב\n*שהריבית אז תהיה גבוהה יותר*?", "והאם", "שהריבית", ""),
 ("מוזמנים לעקוב\n*לחדשות נוספות מעולם הנדל״ן*.", "מוזמנים", "לחדשות", ""),
]

N='#0F2A47'; TQ='#0C7268'
def head(src,date): return (f'<div style="display:flex;justify-content:space-between;align-items:center;gap:20px;border-bottom:4px solid {N};padding-bottom:16px">'
                            f'<span style="font-size:36px;font-weight:700">{src}</span><span style="font-size:36px;font-weight:700;color:{TQ}">{date}</span></div>')

CLIP=(f'<div class="paper" style="padding:28px 36px 56px">{head("בנק ישראל · טיוטת חוזר","13.12.2026")}'
      '<div style="font-weight:700;font-size:52px;line-height:1.3;margin-top:20px">מגבלות על מבצעי המימון של הקבלנים יישארו <span class="hl">עד סוף 2027</span></div></div>')

STAT=(f'<div class="paper" style="padding:28px 36px 56px">{head("משרד האוצר, דרך גלובס","ספטמבר 2026")}'
      '<div style="display:flex;align-items:center;gap:28px;margin-top:18px"><span class="hl" style="font-weight:700;font-size:150px;line-height:1.1;direction:ltr">45%</span>'
      '<span style="font-weight:700;font-size:44px;line-height:1.3">מהעסקאות מקבלן כללו הטבת מימון</span></div></div>')

def box(on): return (f'<span style="flex:none;width:44px;height:44px;border:4px solid {N};border-radius:6px;box-sizing:border-box;margin-top:8px;display:flex;align-items:center;justify-content:center;'
                     f'color:{TQ};font-size:46px;font-weight:700;line-height:1">{"✓" if on else ""}</span>')
def checklist(a,b): return (f'<div class="paper" style="padding:28px 36px 56px"><div style="font-weight:700;font-size:44px;border-bottom:4px solid {N};padding-bottom:16px">לפני שחותמים על דירה מקבלן</div>'
                            f'<div style="display:flex;gap:20px;align-items:flex-start;margin-top:24px">{box(a)}<span style="font-weight:600;font-size:38px;line-height:1.4;text-wrap:balance">מתי בדיוק משלמים את רוב הסכום?</span></div>'
                            f'<div style="display:flex;gap:20px;align-items:flex-start;margin-top:16px">{box(b)}<span style="font-weight:600;font-size:38px;line-height:1.4;text-wrap:balance">תוכלו לעמוד בריבית גבוהה יותר?</span></div></div>')

# (html, start, end, top, [(anchor, variant_html)], rotation)
SLIDES=[
 (CLIP, "ההגבלות", "למה", 860, [], -1.4),
 (STAT, "בספטמבר", "ופה", 860, [], 1.2),
 (checklist(False,False), "שתי", "מוזמנים", 850, [("תדעו", checklist(True,False)), ("והאם", checklist(True,True))], -1.0),
]

# camera: A = front (~75-80%, every punchline). B = side angle, set-up lines only. Close-ups only without a slide.
CAM=[(0,1.12,'A'), ("בנק",1.0,'B'), ("שנוגע",1.14,'A'), ("אז#2",1.0,'A'), ("ההגבלות",1.0,'B'), ("צפויות",1.0,'A'),
     ("ופה",1.2,'A'), ("ואת",1.0,'B'), ("בריבית",1.15,'A'), ("אז#3",1.0,'A'), ("מוזמנים",1.12,'A')]
