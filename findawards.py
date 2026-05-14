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
        return awList

if __name__ == '__main__':

    app=findAwards(sys.argv[1], sys.argv[2])
    if app.awlist:
        for row in app.awlist:
            #print(row)
            print('{} {}, {}, {}, {}'.format(\
                                  row['RANK'],
                                  row['AWARD'],
                                  row['STATION'],
                                  row['NAME'],
                                  row['OPERATORS']))
