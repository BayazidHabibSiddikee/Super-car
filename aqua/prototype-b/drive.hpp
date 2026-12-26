#pragma once
#include <algorithm>
#include <cmath>
namespace aqua_b {
struct Output { float left, right, servo_degrees; };
// Commands normalized after reversing the electrical polarity of one mirrored motor.
// Servo positive is right. Apply the appropriate sign at installation.
inline Output drive(float throttle,float turn,bool armed,bool fresh,bool leak) {
    if(!armed || !fresh || leak || !std::isfinite(throttle) || !std::isfinite(turn)
       || std::abs(throttle)>1 || std::abs(turn)>1) return {};
    float delta=.48f*turn;
    float scale=1+std::abs(delta);
    return {throttle*(1+delta)/scale,throttle*(1-delta)/scale,15*turn};
}
}
