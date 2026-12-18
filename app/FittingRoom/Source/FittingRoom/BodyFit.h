#pragma once
#include <cmath>
#include <algorithm>

namespace FormaFit {
#include "Tapes.inl"
// Parameters 0..6 are shape priors. Remaining six are optional cm targets.
// A zero requested length leaves that tape unconstrained.
inline constexpr double Low[]={0,20,45,0,-1,-1,-1,146,38,65,52,70,35,-1,-1};
inline constexpr double High[]={1,62,110,1,1,1,1,194,58,125,115,130,80,1,1};
struct Model {
    double input[15]={0,30,65};
    double weights[16]={};
    double actual[6]={};
    double residual=0;
    void measure(){
        int edge=0;
        for(int tape=0;tape<6;++tape){
            actual[tape]=0;
            for(int i=0;i<Counts[tape];++i,++edge){
                double square=0;
                for(int axis=0;axis<3;++axis){
                    double d=Edge[edge][0][axis];
                    for(int j=0;j<14;++j)d+=Edge[edge][j+1][axis]*weights[j];
                    square+=d*d;
                }
                actual[tape]+=std::sqrt(square);
            }
        }
    }
    bool solve(){
        for(int i=0;i<15;i++){
            if(i>=7 && i<13 && input[i]==0)continue;
            if(!std::isfinite(input[i])||input[i]<Low[i]||input[i]>High[i])return false;
        }
        std::fill(weights,weights+16,0.);
        weights[14]=input[13]; weights[15]=input[14];
        weights[0]=input[0];
        weights[1]=(input[1]-30)/32.;
        weights[2]=std::max(0.,(input[2]-65)/45.);
        weights[3]=std::max(0.,(65-input[2])/20.);
        for(int j=3;j<7;j++)weights[j+1]=input[j];
        // Coordinate Newton steps with bounded coefficients and updated tape lengths.
        for(int pass=0;pass<8;++pass){
            for(int j=0;j<6;j++){
                if(!input[j+7])continue;
                double &w=weights[j+8];
                measure();
                const double before=actual[j];
                w+=.001;
                measure();
                const double slope=(actual[j]-before)*1000;
                w-=.001;
                if(std::abs(slope)>.01)
                    w=std::clamp(w+(input[7+j]-before)/slope,-1.,1.);
            }
        }
        measure();
        residual=0;
        for(int j=0;j<6;j++)if(input[7+j])
            residual=std::max(residual,std::abs(actual[j]-input[7+j]));
        return true;
    }
};
}
