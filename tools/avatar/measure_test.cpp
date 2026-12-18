#include "BodyFit.h"
#include <cassert>
#include <cstdio>
#include <limits>

int main(){
    for(int profile=0;profile<6;profile++){
        FormaFit::Model m;
        switch(profile){
        case 1:m.input[2]=48;break;
        case 2:m.input[2]=110;break;
        case 3:m.input[8]=50;break;
        case 4:m.input[11]=105;break;
        case 5:m.input[0]=.8;m.input[3]=.35;break;
        }
        assert(m.solve());
        for(int i=0;i<6;i++)m.input[7+i]=m.actual[i]+(i%2?-.7:1.1);
        assert(m.solve() && m.residual<.1);
        const auto prior=m;
        assert(m.solve());
        for(int i=0;i<6;i++)assert(std::abs(m.actual[i]-prior.actual[i])<.00001);
        printf("profile %d simultaneous residual %.5f cm\n",profile,m.residual);
    }
    FormaFit::Model bad;
    bad.input[7]=194;
    bad.input[8]=38;
    bad.input[9]=125;
    assert(bad.solve() && bad.residual>.5);
    bad.input[2]=std::numeric_limits<double>::quiet_NaN();
    assert(!bad.solve());
    bad.input[2]=65;
    bad.input[1]=17;
    assert(!bad.solve());
}
