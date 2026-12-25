from dkengine import W,CORAL,TQ,NAVY
R='/home/claude/barur-site/social/heygen/'
NUM=88; RAW=R+"raw/dk88-hidden-costs.mp4"; WORDS=R+"words/dk88-hidden-costs.json"
HL=['הסיפור', 'כסף', 'בסוף', 'הבנק']
END_FROM='תשלחו'
SCENES=[
 {'word':'הסיפור','els':[('head',0,'ההצעה *לא מספרת הכול*',80,780)]},
 {'at':'מעבר','word':'התקופה','els':[('cards',[('תיק','*פתיחת תיק*','doc',True),('שמאי','*שמאי*','house',True),('משכון','*רישום משכון*','lock',True),('ביטוחי','*ביטוחים*','coin',True)],860)]},
 {'at':'כל#4','word':'כסף','els':[('head','כסף','קטן + קטן = *כסף*',84,780)]},
 {'at':'ולפעמים','word':'בסוף','els':[('lines',[('נמוכה','ריבית *נמוכה יותר*',52),('בסוף','יוצאת *יקרה יותר*',52)],880,110)]},
 {'at':'ריבית#2','word':'הבנק','els':[('cards',[('בהצעה','*ריבית*: נראית טוב בהצעה','percent',True),('כוללת','*עלות כוללת*: נראית בחשבון','wallet',True)],860)]},
]
