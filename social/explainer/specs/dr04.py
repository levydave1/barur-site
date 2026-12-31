# דקה נוספת · אקטואליה 04 (31.12.2026): הטבות הבנייה בנגב הוארכו עד 31.1. טקסט מאושר של דוד, קול 1.2 מ-HeyGen.
import os
_R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
RAW='/tmp/raw/dr04-a.mp4'      # A = front, look bcfe3115 (also the voice source)
RAW_B='/tmp/raw/dr04-b.mp4'    # B = side, look ca3506b9, lip-synced to social/heygen/audio/dr04-voice.mp3
WORDS=f'{_R}/heygen/words/dr04-a.json'
SPEED=1.0  # the voice is already at 1.2

SCRIPT="""אם אתם לא מקבלים הטבה על דירה, מי קיבל אותה? בנגב, על תשעת אלפים דירות, כבר יש תשובה.
אתמול הממשלה האריכה עד סוף ינואר את הטבות הבנייה באזורי עדיפות לאומית. חמישה עשר מכרזי קרקע, בערך תשעת אלפים דירות. ביניהם דימונה, באר שבע, ירוחם, שדרות ומצפה רמון.
למי ההטבה? קודם כול ליזמים, שמקבלים קרקע בתנאים טובים יותר, כדי שיהיה להם שווה לבנות פה.
בחלק מהמכרזים יש גם מסלול מחיר מטרה, דירה בהנחה לזכאים. שם ההנחה כבר מגיעה אליכם.
ופה החלק שלא מספרים לכם: מכרז זה עוד לא דירה. אחרי הזכייה מתכננים, מוציאים היתר ובונים. ובנייה של דירה בישראל לוקחת היום, בממוצע, יותר משלוש שנים.
אז אם אתם מחפשים דירה בנגב עכשיו, המכרזים האלה הם לא התשובה לשנה הקרובה. מה שכן שווה לבדוק כבר היום: יש לכם זכאות ממשרד השיכון, או הלוואת מקום? אלה הטבות של המדינה למי שקונה דירה.
ברגע שההטבות האלה יגיעו אליכם, אני מעדכן. תעקבו, ותשלחו את זה למי שמחפש דירה בנגב."""

CAPS=[
 ("אם אתם *לא מקבלים*\nהטבה על דירה,", "אם", "לא", "hook"),
 ("*מי קיבל אותה*?", "מי", "מי", "hook"),
 ("בנגב, על *9,000 דירות*,", "בנגב", "תשעת", "hook"),
 ("*כבר יש תשובה*.", "כבר", "כבר", "hook"),
 ("אתמול הממשלה\n*האריכה עד סוף ינואר*", "אתמול", "האריכה", ""),
 ("את הטבות הבנייה\nבאזורי עדיפות לאומית.", "את", None, ""),
 ("*15 מכרזי קרקע*,", "חמישה", "חמישה", ""),
 ("בערך *9,000 דירות*.", "בערך", "תשעת#2", ""),
 ("ביניהם דימונה, *באר שבע*,\nירוחם, שדרות ומצפה רמון.", "ביניהם", "באר", ""),
 ("*למי ההטבה*?", "למי", "למי", ""),
 ("קודם כול *ליזמים*,", "קודם", "ליזמים", ""),
 ("שמקבלים קרקע\nבתנאים טובים יותר,", "שמקבלים", None, ""),
 ("כדי שיהיה להם\n*שווה לבנות פה*.", "כדי", "שווה", ""),
 ("בחלק מהמכרזים יש גם\nמסלול *מחיר מטרה*,", "בחלק", "מחיר", ""),
 ("*דירה בהנחה* לזכאים.", "דירה#2", "דירה#2", ""),
 ("שם ההנחה\n*כבר מגיעה אליכם*.", "שם", "כבר#2", ""),
 ("ופה החלק *שלא מספרים לכם*:", "ופה", "שלא", ""),
 ("*מכרז זה עוד לא דירה*.", "מכרז", "מכרז", ""),
 ("אחרי הזכייה מתכננים,\nמוציאים היתר ובונים.", "אחרי", None, ""),
 ("ובנייה של דירה בישראל\nלוקחת היום, בממוצע,", "ובנייה", None, ""),
 ("*יותר משלוש שנים*.", "יותר#2", "יותר#2", ""),
 ("אז אם אתם מחפשים\nדירה בנגב עכשיו,", "אז", None, ""),
 ("המכרזים האלה הם *לא התשובה*\nלשנה הקרובה.", "המכרזים", "לא#3", ""),
 ("מה שכן *שווה לבדוק*\nכבר היום:", "מה", "שווה#2", ""),
 ("יש לכם *זכאות ממשרד השיכון*,\nאו *הלוואת מקום*?", "יש#3", "זכאות", ""),
 ("*אלה הטבות של המדינה*\nלמי שקונה דירה.", "אלה", "אלה", ""),
 ("ברגע שההטבות האלה\n*יגיעו אליכם*, אני מעדכן.", "ברגע", "יגיעו", ""),
 ("תעקבו, ותשלחו את זה\n*למי שמחפש דירה בנגב*.", "תעקבו", "למי#3", ""),
]

N='#0F2A47'; TQ='#0C7268'
def head(src,date): return (f'<div style="display:flex;justify-content:space-between;align-items:center;gap:20px;border-bottom:4px solid {N};padding-bottom:16px">'
                            f'<span style="font-size:36px;font-weight:700">{src}</span><span style="font-size:36px;font-weight:700;color:{TQ}">{date}</span></div>')

EXT=(f'<div class="paper" style="padding:28px 36px 56px">{head("משרד הבינוי והשיכון","30.12.2026")}'
     '<div style="font-weight:700;font-size:50px;line-height:1.3;margin-top:20px">הטבות הבנייה באזורי עדיפות לאומית <span class="hl">הוארכו עד 31.1.2027</span></div>'
     '<div style="font-weight:600;font-size:38px;margin-top:14px">15 מכרזי קרקע · כ-9,000 דירות</div></div>')

BUILD=(f'<div class="paper" style="padding:28px 36px 56px">{head("הלמ״ס","2025")}'
       '<div style="display:flex;align-items:center;gap:28px;margin-top:18px"><span class="hl" style="font-weight:700;font-size:140px;line-height:1.1;direction:ltr">37.8</span>'
       '<span style="font-weight:700;font-size:44px;line-height:1.3">חודשים: משך בנייה ממוצע של דירה</span></div></div>')

def box(on): return (f'<span style="flex:none;width:44px;height:44px;border:4px solid {N};border-radius:6px;box-sizing:border-box;margin-top:8px;display:flex;align-items:center;justify-content:center;'
                     f'color:{TQ};font-size:46px;font-weight:700;line-height:1">{"✓" if on else ""}</span>')
def row(on,txt): return f'<div style="display:flex;gap:20px;align-items:flex-start;margin-top:24px">{box(on)}<span style="font-weight:600;font-size:40px;line-height:1.4">{txt}</span></div>'
def checklist(a,b): return (f'<div class="paper" style="padding:28px 36px 56px"><div style="font-weight:700;font-size:44px;border-bottom:4px solid {N};padding-bottom:16px">שווה לבדוק כבר היום</div>'
                            f'{row(a,"זכאות ממשרד השיכון")}{row(b,"הלוואת מקום")}</div>')

# (html, start, end, top, [(anchor, variant_html)], rotation)
SLIDES=[
 (EXT, "אתמול", "למי", 860, [], -1.4),
 (BUILD, "ובנייה", "אז", 860, [], 1.2),
 (checklist(False,False), "יש#3", "ברגע", 850, [("זכאות", checklist(True,False)), ("הלוואת", checklist(True,True))], 1.0),
]

# camera: A = front (~75-80%, every punchline). B = side angle, set-up lines only, never under a slide.
CAM=[(0,1.12,'A'), ("אתמול",1.0,'A'), ("למי",1.15,'A'), ("שמקבלים",1.0,'B'), ("כדי",1.0,'A'), ("בחלק",1.0,'B'),
     ("שם",1.12,'A'), ("ופה",1.2,'A'), ("אחרי",1.0,'B'), ("ובנייה",1.0,'A'), ("אז",1.0,'B'), ("המכרזים",1.1,'A'),
     ("יש#3",1.0,'A'), ("ברגע",1.12,'A')]
