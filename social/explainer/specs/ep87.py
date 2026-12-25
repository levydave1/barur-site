from dkengine import W,CORAL,TQ,NAVY
R='/home/claude/barur-site/social/heygen/'
NUM=87; RAW=R+"raw/dk87-guarantor.mp4"; WORDS=R+"words/dk87-guarantor.json"
HL=['ערב', 'נוסף', 'הראשון', 'להם#2']
END_FROM='תשלחו'
SCENES=[
 {'word':'לדעת','els':[('head',0,'ההורים חתמו? *שיידעו את זה*',76,780)]},
 {'at':'יש#2','word':'כמוכם','els':[('cards',[('ערב#2','*ערב*: רק אם לא משלמים','scale',True),('נוסף#2','*לווה נוסף*: כל החוב, מהיום הראשון','doc',True)],860)]},
 {'at':'ולזה','word':'להם','els':[('head','ההורים#2','החוב נספר *גם להורים*',76,780)]},
 {'at':'אז','word':'אומר','els':[('lines',[('לחתום','לפני שמבקשים *לחתום*',52),('חותמים','מבינים *על מה* חותמים',52)],880,110)]},
]
