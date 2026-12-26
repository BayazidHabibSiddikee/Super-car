#include "drive.hpp"
#include <cassert>
int main(){
  using aqua_b::drive;
  for(int i=-10;i<=10;i++) for(int j=-10;j<=10;j++){
    auto d=drive(i/10.f,j/10.f,true,true,false);
    assert(std::abs(d.left)<=1 && std::abs(d.right)<=1 && std::abs(d.servo_degrees)<=15);
    assert(d.left*i>=0 && d.right*i>=0 && (d.left-d.right)*i*j>=0);
    if(!j) assert(d.left==d.right);
    if(!i) assert(!d.left && !d.right);
  }
  for(int m=0;m<8;m++) if(m!=3){
    auto d=drive(1,1,m&1,m&2,m&4);
    assert(!d.left && !d.right && !d.servo_degrees);
  }
  assert(!drive(NAN,1,true,true,false).left);
}
