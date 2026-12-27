// Aqua V5 concept. Millimetres. Local +Z faces away from vehicle.
// Use -D 'deployment=1' for water. Inspect the entire sweep before detailing.
deployment=0; // [0:0.05:1]
$fn=48;
module disc(r,h) { cylinder(r=r,h=h,center=true); }
module roller() {
  translate([25,0,0]) rotate([90,0,0]) {
    color("silver") disc(1,13.8);
    color("#202938") scale([5,5,6.1]) sphere(1);
  }
}
module blade(a) {
  // Radial hinge: flat against face on land, axial extension when deployed.
  translate([10,0,12]) rotate([a,0,0]) {
    color("#00bbcc") translate([0,0,-0.65]) cube([17,9,1.3]);
    color("silver") rotate([0,90,0]) cylinder(r=1.2,h=17);
  }
}
module wheel(t) {
  color("#164b9b") difference(){
    disc(19,18);
    disc(1.6,24); // placeholder shaft bore
  }
  for(i=[0:11]) rotate([0,0,i*30]) {
    roller();
    color("#164b9b") rotate([0,0,15]) translate([17,-0.8,-3]) cube([8,1.6,6]);
  }
  for(i=[0:5]) rotate([0,0,i*60]) blade(90*min(1,max(0,t)));
}
wheel(deployment);
