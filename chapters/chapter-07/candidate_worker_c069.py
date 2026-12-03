"""Trusted, fixed teaching fixture. Never use this script to execute untrusted code."""
import json
import sys

def main():
    data=json.load(sys.stdin)
    variant=data['variant']
    if variant not in ('inclusive','exclusive','always-allow'):
        raise ValueError('unknown fixture')
    out=[]
    for age in data['ages']:
        if type(age) is not int or age < 0:
            out.append('invalid')
        elif variant=='always-allow' or (age<=30 if variant=='inclusive' else age<30):
            out.append('eligible')
        else:
            out.append('expired')
    json.dump(out,sys.stdout)

if __name__=='__main__':
    main()
