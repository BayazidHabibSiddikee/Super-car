#pragma once
#include <array>
#include <cmath>
#include <algorithm>

// Body X right, Y forward, yaw counterclockwise. Positive wheel rotation
// follows the right-hand rule around the outward shaft. Calibrate polarity.
namespace aqua {
using Wheels = std::array<float,4>;
inline Wheels command(float x,float y,float yaw,bool armed,bool dry,
                      bool link_ok,bool wheels_locked) {
    if (!armed || !dry || !link_ok || !wheels_locked ||
        !std::isfinite(x) || !std::isfinite(y) || !std::isfinite(yaw) ||
        std::abs(x)>1 || std::abs(y)>1 || std::abs(yaw)>1) return {};
    Wheels v={x-y-yaw,x+y-yaw,-x+y-yaw,-x-y-yaw};
    float peak=1;
    for (float w:v) peak=std::max(peak,std::abs(w));
    for (float &w:v) w/=peak;
    return v;
}
// IN1 and IN2 duty fractions. Zero is coast. Caller provides PWM and
// zero-drive dwell before reversal. Never send cloud data directly here.
inline std::array<float,2> bridge(float w) {
    if (!std::isfinite(w) || std::abs(w)>1) return {};
    return {std::max(w,0.f),std::max(-w,0.f)};
}
}

