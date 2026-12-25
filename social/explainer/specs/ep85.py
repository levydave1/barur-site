from dkengine import W,CORAL,TQ,NAVY
R='/home/claude/barur-site/social/heygen/'
NUM=85; RAW=R+"raw/dk85-insurance.mp4"; WORDS=R+"words/dk85-insurance.json"
HL=['בדק', 'הבנק', 'פעמיים', 'בדיקה']
END_FROM='תעקבו'
SCENES=[
 {'word':'בדק','els':[('head',0,'ביטוח משכנתה: *משלמים יותר מדי?*',72,780)]},
 {'at':'במשכנתה','word':'הקירות','els':[('cards',[('חיים','*ביטוח חיים*: יתרת ההלוואה','lock',True),('מבנה','*ביטוח מבנה*: הקירות','house',True)],860)]},
 {'at':'ואת','word':'אחרת','els':[('lines',[('הבנק','לא חייבים *דרך הבנק*',54),('אחרת','להשוות *בחוץ*',54)],880,110)]},
 {'at':'ועוד','word':'קירות','els':[('head','פעמיים','מבוטחים *פעמיים*?',84,780)]},
 {'at':'כמה','word':'שמתאימה','els':[('icon','בדיקה','check',W/2,820,150)]},
]
