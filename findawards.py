#!/usr/bin/env python3

import csv, sys

class findAwards():
    def __init__(self, f=None, c=None):
        self.fname=f
        self.station=c
        self.awlist = None
        if c  and f:
            self.awlist=self.getAwlist(f, c)

    def getAwlist(self, fname, call):
        print(f'Reading  {fname} looking for {call}...')
        # Using 'with' ensures the file is automatically closed
        awList = []
        with open(fname, mode='r') as file:
            reader = csv.DictReader(file, delimiter='\t')
            for row in reader:
                if row["STATION"] == call:
                    awList.append(row)
        if len(awList) == 0:
            awList = None
        if awList:
            awList.sort(key=lambda x: x['NAME'])
        return awList

class findAllAwards(findAwards):
    def __init__(self, f=None,
                       c=None,
                       showmeFile=None,
                       moFile=None):
        self.fname=f
        self.station=c
        self.showmeFile = showmeFile
        self.moFile = moFile
        self.awlist = None
        if c  and f:
            self.awlist=self.getAwlist(f, c, showmeFile, moFile)

    def getAwlist(self, fname, call, smFile=None, moFile=None):
        awList = []
        ctList = None
        smList = None
        moList = None

        ctList = super().getAwlist(fname, call) # Call parent to read certs
        if ctList:
            for ct in ctList:
                awList.append(ct)

        if smFile:
            smList = super().getAwlist(smFile, call) # Call parent to get SHOME certs
            if smList:
                for sm in smList:
                    sm['RANK']=''
                    sm['AWARD'] = 'SPELL SHOWME'
                    awList.append(sm)

        if moFile:
            moList = super().getAwlist(moFile, call) # Call parent to get SHOME certs
            if moList:
                for mo in moList:
                    mo['RANK']=''
                    mo['AWARD'] = 'SPELL MISSOURI'
                    awList.append(mo)

        if awList:
            awList.sort(key=lambda x: x['NAME'])
        return awList


if __name__ == '__main__':

    call=None
    certs = None
    show = None
    mo = None

    if len(sys.argv)>1:
        certs = sys.argv[1]
    else:
        exit()
    if len(sys.argv)>2:
        call = sys.argv[2]
    if len(sys.argv)>3:
        show = sys.argv[3]
    if len(sys.argv)>4:
        mo = sys.argv[4]
    app=findAllAwards(certs, call, show, mo)
    if app.awlist:
        for row in app.awlist:
            #print(row)
            print('{} {}, {}, {}, {}'.format(\
                                  row['RANK'],
                                  row['AWARD'],
                                  row['STATION'],
                                  row['NAME'],
                                  row['OPERATORS']))
