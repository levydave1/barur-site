from dkengine import W,CORAL,TQ,NAVY
R='/home/claude/barur-site/social/heygen/'
NUM=80; RAW=R+"raw/dk80-year-headlines.mp4"; WORDS=R+"words/dk80-year-headlines.json"
HL=['כותרות', 'שיא', 'ירדה', 'מחזרו', 'בשנה']
END_FROM='תשלחו'
SCENES=[
 {'word':'כותרות','els':[('head',0,'*2026* בחמש כותרות',80,780)]},
 {'at':'אחת','word':'הזמנים','els':[('chips',[('אחת','1. מחירים *ירדו במעט*','down'),('שתיים','2. משכנתאות: *שיא*','up')],840,160)]},
 {'at':'שלוש','word':'מחזרו','els':[('chips',[('שלוש','3. ריבית: *4 הורדות*','percent'),('ארבע#2','4. *דירות שלא נמכרו*','house'),('וחמש','5. *כללים קשוחים, מחזורים*','stamp')],800,145)]},
 {'at':'לוקחים','word':'אותה','els':[('title','בשנה','*פעם בשנה* בודקים','check',TQ,780)]},
]
