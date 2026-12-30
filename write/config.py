# Integer mV, ps. Device commands are serial and each table can be replayed separately.
TOP, STEP, LOW, LENGTH, WEAK = 1440,10,100,30,320
def commands():
    left = 1000-TOP
    gate = [left-30,TOP+30,10]
    return {
      'n': ('n',gate),
      'p': ('p',gate),
      'off': ('a',[-30,30,10,0,1100,20]),
      'high': ('a',[-30,1030,20,950,1050,25]),
      'low': ('a',[-30,1030,20,0,LOW,10]),
      'one': ('a',[-30,950,10,1000,1000,1]),
      'weak': ('a',[-30,950,10,WEAK,WEAK,1]),
    }
