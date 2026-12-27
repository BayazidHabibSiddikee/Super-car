#include "mixer.hpp"
#include <cassert>
using namespace aqua;
int main(){
    auto run=[](float x,float y,float z){return command(x,y,z,true,true,true,true);};
    assert((run(1,0,0)==Wheels{1,1,-1,-1}));
    assert((run(0,1,0)==Wheels{-1,1,1,-1}));
    assert((run(0,0,1)==Wheels{-1,-1,-1,-1}));
    assert(run(NAN,0,0)==Wheels{} && run(2,0,0)==Wheels{});
    for(int m=0;m<15;m++) assert(command(1,1,1,m&1,m&2,m&4,m&8)==Wheels{});
    for(int i=-10;i<=10;++i) for(int j=-10;j<=10;++j) for(int k=-10;k<=10;++k)
        for(float w:run(i/10.f,j/10.f,k/10.f)){
            auto p=bridge(w);
            assert(std::abs(w)<=1 && p[0]*p[1]==0 && p[0]-p[1]==w);
        }
}

