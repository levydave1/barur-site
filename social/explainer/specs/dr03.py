# דקה נוספת · אקטואליה 03 (27.12.2026): ביטולי עסקאות מקבלן. טקסט מאושר של דוד, קול 1.2 מ-HeyGen.
import os
_R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
RAW='/tmp/raw/dr03-a.mp4'      # A = front, look bcfe3115 (also the voice source)
RAW_B='/tmp/raw/dr03-b.mp4'    # B = side, look ca3506b9, lip-synced to social/heygen/audio/dr03-voice.mp3
WORDS=f'{_R}/heygen/words/dr03-a.json'
SPEED=1.0  # the voice is already at 1.2

SCRIPT="""קניתם דירה מקבלן? מה לא מספרים לכם ולמה יש אנשים שמשלמים עכשיו עשרות אלפי שקלים, רק כדי לא לקבל אותה?
לפי ניתוח של הכלכלן הראשי באוצר, עד אוגוסט נרשמו ברשות המסים אלף שמונה מאות עשרים ואחד ביטולים של עסקאות מקבלן, מהשנים אלפיים עשרים ושלוש עד אלפיים עשרים וחמש. בתחילת השנה ידעו על אלף מאתיים תשעים וארבעה. עלייה של ארבעים ואחד אחוז.
למה מבטלים? באוצר כבר בדקו את זה באזור באר שבע. בהרבה מהמקרים, הקונים פשוט לא הצליחו לממן. לא קיבלו משכנתה, או לא עמדו בלוח התשלומים.
וחלק מהקבלנים לקחו על הביטול פיצוי של עשרות אלפי שקלים.
ופה החלק שלא מספרים לכם: במבצע עשרים שמונים, "בלי ריבית" לא תמיד אומר בלי תוספת. באוצר מצאו עסקאות שבהן היתרה צמודה למדד תשומות הבנייה. כלומר, הסכום שתשלמו במסירה יכול לגדול, עוד לפני שלקחתם שקל של משכנתה.
אז לפני שחותמים, שאלה אחת: יש לכם מימון לכל הסכום, ביום המסירה? לא רק למקדמה.
תשלחו את זה למי שמחכה למסירה. אני ממשיך לעקוב אחרי זה."""

CAPS=[
 ("קניתם דירה *מקבלן*?", "קניתם", "מקבלן", "hook"),
 ("*מה לא מספרים לכם*", "מה", "מה", "hook"),
 ("ולמה יש אנשים שמשלמים עכשיו\n*עשרות אלפי שקלים*,", "ולמה", "עשרות", "hook"),
 ("רק כדי *לא לקבל אותה*?", "רק", "לקבל", "hook"),
 ("לפי ניתוח של *הכלכלן הראשי באוצר*,", "לפי", "הכלכלן", ""),
 ("עד אוגוסט נרשמו ברשות המסים", "עד", None, ""),
 ("*1,821 ביטולים*\nשל עסקאות מקבלן,", "אלף", "אלף", ""),
 ("מהשנים 2023 עד 2025.", "מהשנים", None, ""),
 ("בתחילת השנה ידעו על *1,294*.", "בתחילת", "אלף#2", ""),
 ("*עלייה של 41%*.", "עלייה", "עלייה", ""),
 ("למה מבטלים?", "למה", None, ""),
 ("באוצר כבר בדקו את זה\n*באזור באר שבע*.", "באוצר#2", "באזור", ""),
 ("בהרבה מהמקרים, הקונים\n*פשוט לא הצליחו לממן*.", "בהרבה", "פשוט", ""),
 ("לא קיבלו משכנתה,\nאו לא עמדו בלוח התשלומים.", "לא#4", None, ""),
 ("וחלק מהקבלנים לקחו על הביטול", "וחלק", None, ""),
 ("*פיצוי של עשרות אלפי שקלים*.", "פיצוי", "פיצוי", ""),
 ("ופה החלק *שלא מספרים לכם*:", "ופה", "שלא", ""),
 ("במבצע 20/80,", "במבצע", None, ""),
 ("*\"בלי ריבית\"* לא תמיד\nאומר בלי תוספת.", "בלי", "בלי", ""),
 ("באוצר מצאו עסקאות שבהן היתרה", "באוצר#3", None, ""),
 ("*צמודה למדד תשומות הבנייה*.", "צמודה", "צמודה", ""),
 ("כלומר, הסכום שתשלמו במסירה\n*יכול לגדול*,", "כלומר", "יכול", ""),
 ("עוד לפני שלקחתם\nשקל של משכנתה.", "עוד", None, ""),
 ("אז לפני שחותמים, *שאלה אחת*:", "אז", "שאלה", ""),
 ("יש לכם מימון *לכל הסכום*,\nביום המסירה?", "יש#2", "לכל", ""),
 ("*לא רק למקדמה*.", "לא#7", "לא#7", ""),
 ("תשלחו את זה\n*למי שמחכה למסירה*.", "תשלחו", "למי", ""),
 ("אני ממשיך לעקוב אחרי זה.", "אני", None, ""),
]

N='#0F2A47'; TQ='#0C7268'
def head(src,date): return (f'<div style="display:flex;justify-content:space-between;align-items:center;gap:20px;border-bottom:4px solid {N};padding-bottom:16px">'
                            f'<span style="font-size:36px;font-weight:700">{src}</span><span style="font-size:36px;font-weight:700;color:{TQ}">{date}</span></div>')

STAT=(f'<div class="paper" style="padding:28px 36px 56px">{head("הכלכלן הראשי באוצר","עד אוגוסט 2026")}'
      '<div style="display:flex;align-items:center;gap:28px;margin-top:18px"><span class="hl" style="font-weight:700;font-size:140px;line-height:1.1;direction:ltr">1,821</span>'
      '<span style="font-weight:700;font-size:44px;line-height:1.3">ביטולים של עסקאות מקבלן</span></div>'
      '<div style="font-weight:600;font-size:36px;margin-top:10px">בתחילת השנה: 1,294 · <span style="color:#0C7268;direction:ltr;unicode-bidi:isolate">+41%</span></div></div>')

BS=(f'<div class="paper" style="padding:28px 36px 56px">{head("בדיקת האוצר","אזור באר שבע")}'
    '<div style="font-weight:700;font-size:50px;line-height:1.3;margin-top:20px">בהרבה מהמקרים: <span class="hl">הקונים לא הצליחו לממן</span></div></div>')

LINK=(f'<div class="paper" style="padding:28px 36px 56px">{head("ממצאי האוצר","מבצעי 20/80")}'
      '<div style="font-weight:700;font-size:50px;line-height:1.3;margin-top:20px">"בלי ריבית", אבל היתרה <span class="hl">צמודה למדד תשומות הבנייה</span></div></div>')

def box(on): return (f'<span style="flex:none;width:44px;height:44px;border:4px solid {N};border-radius:6px;box-sizing:border-box;margin-top:8px;display:flex;align-items:center;justify-content:center;'
                     f'color:{TQ};font-size:46px;font-weight:700;line-height:1">{"✓" if on else ""}</span>')
def checklist(a): return (f'<div class="paper" style="padding:28px 36px 56px"><div style="font-weight:700;font-size:44px;border-bottom:4px solid {N};padding-bottom:16px">לפני שחותמים על דירה מקבלן</div>'
                          f'<div style="display:flex;gap:20px;align-items:flex-start;margin-top:24px">{box(a)}<span style="font-weight:600;font-size:38px;line-height:1.4;text-wrap:balance">יש לכם מימון לכל הסכום, ביום המסירה?</span></div></div>')

# (html, start, end, top, [(anchor, variant_html)], rotation)
SLIDES=[
 (STAT, "אלף", "למה", 860, [], -1.4),
 (BS, "באוצר#2", "וחלק", 860, [], 1.2),
 (LINK, "באוצר#3", "כלומר", 860, [], -1.2),
 (checklist(False), "שאלה", "תשלחו", 850, [("לכל", checklist(True))], 1.0),
]

# camera: A = front (~75-80%, every punchline). B = side angle, set-up lines only, never under a slide.
CAM=[(0,1.12,'A'), ("לפי",1.0,'B'), ("אלף",1.0,'A'), ("למה",1.15,'A'), ("באוצר#2",1.0,'A'), ("וחלק",1.0,'B'),
     ("פיצוי",1.14,'A'), ("ופה",1.2,'A'), ("במבצע",1.0,'B'), ("בלי",1.0,'A'), ("כלומר",1.0,'A'), ("עוד",1.0,'B'),
     ("אז",1.0,'A'), ("תשלחו",1.12,'A')]
