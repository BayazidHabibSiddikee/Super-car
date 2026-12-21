"""Planar rigid linkage closure sweep. Nominal lengths in mm, angles in degrees."""
from math import radians, degrees, sqrt
from cmath import exp, phase

pivot = 24.5+167j
arm = 22.26+156.2j-pivot
span = 44.52
servo = 5.25+145j
radius = 11.2


def solve(angle):
    right = pivot+arm*exp(1j*radians(angle))
    lp = -pivot.conjugate()
    delta = right-lp
    d = abs(delta)
    x = (d*d+abs(arm)**2-span**2)/(2*d)
    left = lp+delta/d*complex(x,-sqrt(abs(arm)**2-x*x))
    axis = (right-left)/span
    slot = (right+left)/2+5.25*axis
    offset = (servo-slot)/axis
    travel = offset.imag+sqrt(radius**2-offset.real**2)
    pin = slot+1j*axis*travel
    assert abs(abs(pin-servo)-radius)<1e-7 and abs(abs(axis)-1)<1e-7
    return degrees(phase((left-lp)/(-arm.conjugate()))),degrees(phase((pin-servo)/1j)),travel


if __name__=='__main__':
    rows = [(i/10,*solve(i/10)) for i in range(-180,181)]
    assert all(-1.5 <= row[3] <= 0.5 for row in rows)
    for name,column in zip(['Right wheel deg','Left wheel deg','Servo deg','Pin travel mm'],zip(*rows)):
        print(name,round(min(column),3),round(max(column),3))
