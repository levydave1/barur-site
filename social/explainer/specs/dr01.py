# דקה רלוונטית 01: המגבלות על מבצעי הקבלנים נשארות עד סוף 2027 (טיוטת בנק ישראל, 13.12.2026)
import os
_R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
RAW='/tmp/raw/dr01c.mp4'   # angle A (main look 7f029447..., serious face), full quality from the heygen-raw release
RAW_B='/tmp/raw/dr01b.mp4' # angle B (look 1f8f1349...), same audio track (social/heygen/audio/dr01-voice.mp3)
WORDS=f'{_R}/heygen/words/dr01v2-contractor-promos.json'  # same audio, same timings

SCRIPT="""קונים דירה מקבלן, במבצע עשרים שמונים?
אז לפני כמה ימים, בנק ישראל פרסם משהו שנוגע ישירות לכסף שלכם.
ההגבלות על מבצעי המימון של הקבלנים, שהיו אמורות להיגמר בסוף החודש, צפויות להישאר עד סוף אלפיים עשרים ושבע.
למה? כי המבצעים האלה רק מתרחבים. בספטמבר, כמעט חצי מהעסקאות מקבלן כללו הטבת מימון.
ופה החלק שלא מספרים לכם: מבצע כזה לא מוזיל את הדירה. הוא רק דוחה את התשלום.
ובמסירה, תצטרכו לקחת משכנתה בריבית של אז. לא של היום.
אז לפני שחותמים, שתי שאלות. מתי בדיוק משלמים את רוב הסכום? ומה קורה אם הריבית אז תהיה גבוהה יותר?
תשלחו את זה למי שעומד לחתום."""

# (text, start anchor, highlight anchor, style). *x* = the relevant phrase, lights up when spoken.
CAPS=[
 ("קונים דירה מקבלן,\n*במבצע 20/80?*", "קונים", "במבצע", "hook"),
 ("אז לפני כמה ימים, בנק ישראל פרסם", "אז", None, ""),
 ("משהו שנוגע ישירות *לכסף שלכם*.", "משהו", "לכסף", ""),
 ("ההגבלות על מבצעי המימון של הקבלנים,", "ההגבלות", None, ""),
 ("שהיו אמורות להיגמר בסוף החודש,", "שהיו", None, ""),
 ("צפויות להישאר *עד סוף 2027*.", "צפויות", "עד", ""),
 ("למה? כי המבצעים האלה *רק מתרחבים*.", "למה", "רק", ""),
 ("בספטמבר, *כמעט חצי* מהעסקאות מקבלן", "בספטמבר", "כמעט", ""),
 ("כללו הטבת מימון.", "כללו", None, ""),
 ("ופה החלק *שלא מספרים לכם*:", "ופה", "שלא", ""),
 ("מבצע כזה *לא מוזיל* את הדירה.", "מבצע", "לא", ""),
 ("הוא רק *דוחה את התשלום*.", "הוא", "דוחה", ""),
 ("ובמסירה, תצטרכו לקחת משכנתה", "ובמסירה", None, ""),
 ("*בריבית של אז*. לא של היום.", "בריבית", "בריבית", ""),
 ("אז לפני שחותמים, *שתי שאלות*.", "אז#3", "שתי", ""),
 ("מתי בדיוק משלמים *את רוב הסכום*?", "מתי", "רוב", ""),
 ("ומה קורה אם *הריבית* אז\nתהיה גבוהה יותר?", "ומה", "הריבית", ""),
 ("תשלחו את זה *למי שעומד לחתום*.", "תשלחו", "למי", ""),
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
                            f'<div style="display:flex;gap:20px;align-items:flex-start;margin-top:16px">{box(b)}<span style="font-weight:600;font-size:38px;line-height:1.4;text-wrap:balance">מה קורה אם הריבית אז תהיה גבוהה יותר?</span></div></div>')

# (html, start, end, top, [(anchor, variant_html)], rotation)
SLIDES=[
 (CLIP, "ההגבלות", "למה", 860, [], -1.4),
 (STAT, "בספטמבר", "ופה", 860, [], 1.2),
 (checklist(False,False), "שתי", "תשלחו", 850, [("מתי", checklist(True,False)), ("ומה", checklist(True,True))], -1.0),
]

# camera: hard cuts. A = main angle (~78%): every punchline and emphasis. B = side angle (~22%): set-up lines only.
CAM=[(0,1.12,'A'), ("אז",1.0,'B'), ("משהו",1.14,'A'), ("ההגבלות",1.0,'B'), ("צפויות",1.0,'A'),
     ("ופה",1.2,'A'), ("ובמסירה",1.0,'B'), ("בריבית",1.15,'A'), ("אז#3",1.0,'A'), ("תשלחו",1.15,'A')]
