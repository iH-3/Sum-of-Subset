#include <bitset>
// Exact affine interval cover, C++17. No libraries beyond the standard library.
// Run via verify.py. All affine functions are of ten nonnegative tail gaps.
// We return failure for survivors, arithmetic errors and resource bounds.
#include <algorithm>
#include <array>
#include <cstring>
#include <cstdlib>
#include <iostream>
#include <vector>
using namespace std;
using I=long long;
const int N=10;
// f(x) = a[N] + sum_i a[i]*x[i].
struct F{
    I a[N+1];
    F()=default;
    F(I x):a{} {a[N]=x;}
    I& operator[](int i){return a[i];}
    F operator+(F b)const{for(int i=0;i<=N;i++)b[i]+=a[i];return b;}
    F operator-(F b)const{for(int i=0;i<=N;i++)b[i]=a[i]-b[i];return b;}
    F operator*(I x)const{F b;for(int i=0;i<=N;i++)b[i]=a[i]*x;return b;}
};
long long pivots=0,pairs=0;
// Feasibility dictionary. Each row is a nonnegative variable expressed
// in terms of the N current nonbasic variables, over common denominator d.
// The first N rows track original coordinates, and never leave that role.
// Add f >= 0. A negative constant with no positive coefficient proves
// infeasibility. All other basis changes are checked exact substitutions.
struct LP{
    int n=N,idx[1200],col[N];I d=1; F rows[1200];
    LP(){for(int j=0;j<N;j++)idx[j]=col[j]=j,rows[j]=F(0),rows[j][j]=1;}
    LP(const LP& b):n(b.n),d(b.d){memcpy(col,b.col,sizeof col);memcpy(idx,b.idx,sizeof(int)*n);memcpy(rows,b.rows,sizeof(F)*n);}
    F eval(F f)const{
        for(I v:f.a)if(v< -1000000||v>1000000)abort();
        F h(f.a[N]*d);
        for(int i=0;i<N;i++)if(f[i])h=h+rows[i]*f[i];
        return h;
    }
    bool possible(F f)const{auto h=eval(f);return *max_element(h.a,h.a+N)>0||h[N]>=0;}
    bool add(F f){
        F h=eval(f);for(I x:h.a)if(x>1000000000||x< -1000000000)abort();
        if(h[N]>=0&&*min_element(h.a,h.a+N)>=0)return true;
        if(n>=1200){cerr<<"ROWS";abort();}rows[n]=h;idx[n]=n;n++;
        int iter=0;
        while(true){
            int i=-1,j=-1;
            for(int k=N;k<n;k++)if(rows[k][N]<0&&(i<0||idx[k]<idx[i]))i=k;
            if(i==-1)return true;
            F z=rows[i];
            for(int k=0;k<N;k++)if(z[k]>0&&(j<0||col[k]<col[j]))j=k;
            if(j==-1)return false;
            if(++iter>10000)abort();
            pivots++;
            I p=z[j];z[j]=-d;
            for(int k=0;k<n;k++)if(k!=i){
                I b=rows[k][j];rows[k][j]=0;
                if(b==0&&p==d)continue;
                for(int l=0;l<=N;l++){I v=rows[k][l]*p-b*z[l];I t=v/d;if(t*d!=v||t>1000000000||t< -1000000000)abort();rows[k][l]=t;}
            }
            rows[i]=z*(-1);d=p;swap(idx[i],col[j]);
        }
    }
};
// A segment denotes integers strictly above l and at most r. len is a capacity.
struct Seg{F l,r; int len,id;};
struct Side{F S;Seg t[13];vector<F> pts;} sides[2];
int m;
F a[2][10],extreme[2][4]; int shift,pattern; bool interleaved; int jointDepth;
int ne[2]={2,0};
int rank_[2]; vector<F> low[2];
void build(int h,int r,int s){
    rank_[h]=r;Side &b=sides[h];b.S=r*(r+1)/2;for(int i=0;i<ne[h];i++)b.S=b.S+a[h][i];b.pts.clear();
    int j0=ne[h], mid=6-j0;
    if(j0>=0){
        for(int j=0;j<4;j++)extreme[h][j]=a[h][j0+j];
    }else{
        int u=0,v=0;
        for(int j=0;j<4;j++)
            extreme[h][j]=(pattern>>j&1)?F(r+(++u)):a[h][v++];
    }
    F p=extreme[h][0],q=extreme[h][1],c=extreme[h][2],L=extreme[h][3];
    r+=h?shift:0;s+=h?0:shift; F l=L-c-p-q,alpha=c-p-q,beta=alpha-L+c;
    F y[10];for(int i=0;i<mid;i++)y[i]=F()-a[1-h][mid-1-i];for(int i=mid;i<10;i++)y[i]=a[h][i-mid];
    for(int i=0;i<13;i++){
        F x=(i==12?alpha:i==11?beta:i==mid?l:l+y[i-(i>mid)]);
        int f=i==mid?2:1;
        b.t[i]={x-s*f-1,x+r*f,f*(r+s)+1,i};}
    for(int i=0;i<10;i++)for(int j=i;j<10;j++)b.pts.push_back(l+y[i]+y[j]);
    for(int i=0;i<9;i++)for(F f:{alpha,beta})b.pts.push_back(f+y[i]);
    for(F f:{q*2+c+L,q*3+L,c*2+q*2,q*3+c,q*4})b.pts.push_back(f-L-c-q-p);
    low[h]=b.pts;
    for(int i=0;i<4+j0;i++)for(int j=max(1,i);j<4+j0;j++)for(int k=max(2,j);k<4+j0;k++)for(int w=max(3,k);w<4+j0;w++)
        low[h].push_back(y[9-i]+y[9-j]+y[9-k]+y[9-w]-p-q-c-L);

}
struct Gap{F u,v; int h,id;};
using Gaps=vector<Gap>;
long long depthct[3],tried[3],refines=0;
int lim=78;
// Count possible isolated labels in each gap in a larger rational domain.
// The pass limit affects speed only. No survivor is certified as impossible.
bool refine(LP& p,const Gaps& gaps){
    for(int pass=0;pass<2;pass++){
        long long old=pivots;
        for(auto g:gaps){
            F width=g.v-g.u;
            if(!p.possible(width-1))continue;
            int n=0;
            for(auto t:sides[g.h].pts){
                if(!p.possible(t-g.u-1)||!p.possible(g.v-t))continue;
                LP q(p); if(q.add(width-1)&&q.add(t-g.u-1)&&q.add(g.v-t))n++;
            }
            if(!p.add(F(n)-width))return false;
        }
        if(pivots==old&&pass>=1)break;
    }
    return true;
}


// All positive gaps on one side are disjoint in a real solution.
// Charge a given label only once in any consecutive block.
bool aggregate(LP& p, const Gaps& gaps){
    for(int h=0;h<2;h++){
        F w[14];bitset<78> mask[14];int n=0;
        for(auto g:gaps)if(g.h==h){
            F width=g.v-g.u;
            if(!p.possible(width-1))continue;
            LP b(p);if(!b.add(width-1))continue;
            int j=0;
            for(auto t:sides[h].pts){
                if(b.possible(t-g.u-1)&&b.possible(g.v-t)){
                      LP q(b);if(q.add(t-g.u-1)&&q.add(g.v-t))mask[n].set(j);}
                j++;
            }
            if(!p.add(F(mask[n].count())-width))return false;
            w[n++]=width;
        }
        for(int i=0;i<n;i++){
             bitset<78> u=mask[i]; F c=w[i];
             for(int j=i+1;j<n;j++){
                 c=c+w[j]; bool dupl=(mask[j]&u).any();u|=mask[j];
                 if(dupl&&!p.add(F(u.count())-c))return false;
             }
        }
    }
    return true;
}

// If the a-th integer after an interval is uncovered at the current
// basis, branch on shorter gap or equality with one of the 78 labels.
bool test(LP& p,const Gaps& gaps,int depth=0,int phase=0){
    if(depth>60)abort();
    if(depth==0&&phase==0&&!refine(p,gaps))return false;
    while(phase<2){
        int h=phase, k=rank_[1-h];
        auto& s=sides[h];
        int i=11;for(auto g:gaps)if(g.h==h&&g.id>=0)i=min(i,g.id);if(!i||i>10||(interleaved&&(h==1||i<6-ne[0]))){phase++;continue;}F end=s.t[i].l;
        F prevs[]={s.t[i-1].r,s.t[12].r,F(-k*(k+1)/2)};
        F nexts[]={end,s.S};
        int n=0,big=(int)low[h].size();
        for(int rep=0;rep<8;rep++){
            LP b(p);bool possible=true;
            int mid=(n+big)/2;
            for(auto u:prevs)for(auto v:nexts)if(possible&&!b.add(v-u-mid))possible=false;
            if(!possible){big=mid;continue;}
            int cnt=0;
            for(F t:low[h]){
                LP q(b);bool ok=true;
                for(F u:prevs)if(ok&&!q.add(t-u))ok=false;
                for(F v:nexts)if(ok&&!q.add(v-t))ok=false;
                if(ok)cnt++;
            }
            if(cnt<=mid)big=mid;else n=mid;
            if(big-n<=1)break;
        }
        bool implied=false;
        for(F u:prevs)for(F v:nexts){LP q(p);if(!q.add(v-u-big))implied=true;}
        if(implied){phase++;continue;}
        for(F u:prevs)for(F v:nexts){
           LP q(p); if(q.add(u+big-v)&&test(q,gaps,depth,phase+1))return true;
        }
        return false;
    }
    if(depth==0&&!refine(p,gaps))return false;
    if(depth<=jointDepth&& !aggregate(p,gaps))return false;
    for(auto g:gaps){
        F w=g.v-g.u;auto z=p.eval(w);
        if(z[N]<=0)continue;
        int a=1;for(;a<=lim && a*p.d<=z[N]+p.d-1;a++){
            bool hit=false;for(auto t:sides[g.h].pts)if(p.eval(t-g.u-a)[N]==0){hit=true;break;}
            if(!hit)break;
        }
        if((a-1)*p.d>=z[N])continue;
        LP q(p);if(q.add(F(a-1)-w)&&test(q,gaps,depth+1,2))return true;
        for(auto t:sides[g.h].pts){LP r(p);if(r.add(w-a)&&r.add(t-g.u-a)&&r.add(g.u+a-t)&&test(r,gaps,depth+1,2))return true;}
        return false;
    }
    for(int h=0;h<2;h++){
        Side &s=sides[h];int k=rank_[1-h];
        F lo=F(rank_[h])-extreme[h][0];
        I first=max<I>(-k*(k+1)/2,p.eval(lo)[N]/p.d+1);
        for(I z=-1;z>=first;z--){
            bool hit=false;
            for(auto e:s.t)if(p.eval(e.l+1)[N]<=z*p.d&&z*p.d<=p.eval(e.r)[N]){hit=true;break;}
            if(hit)continue;
            for(auto t:low[h])if(p.eval(t)[N]==z*p.d){hit=true;break;}
            if(hit)continue;
            auto check=[&](F a,F b){
                if(!p.possible(a)||!p.possible(b))return false;
                LP r(p);return r.add(a)&&r.add(b)&&test(r,gaps,depth+1,2);};
            if(check(lo-z,0))return true;
            for(auto e:s.t)if(check(F(z-1)-e.l,e.r-z))return true;
            for(auto t:low[h])if(check(t-z,F(z)-t))return true;
            return false;
        }
    }
    return true;
}

bool interleaved_check(LP& p,const Gaps& gaps){
    int mask[2]={};
    for(auto g:gaps)if(g.id>=0)mask[g.h]|=1<<g.id;
    for(int h=0;h<2;h++){
        int middle=6-ne[h];if(!(mask[h]>>middle&1))continue;
        for(int i=min(middle,4);i<=max(middle,6);i++){
            if(mask[h]>>i&1)continue;
            auto e=sides[h].t[i];
            if(i<middle){if(!p.add(F()-e.r))return false;}
            else if(!p.add(e.l-sides[h].S))return false;
        }
        int inside=(pattern&4?3:2)-shift;
        for(int j=0;j<inside;j++)if(mask[h]>>(h?middle+1+j:middle-1-j)&1)return false;
    }
    return test(p,gaps);
}

bool phase_check(LP& p,const Gaps& gaps){
    if(interleaved)return interleaved_check(p,gaps);
    int mask[2]={},ints[2]={};
    for(auto g:gaps)if(g.id>=0)mask[g.h]|=1<<g.id;
    ints[1]=(1<<shift)-1;
    for(int h:{0,1}){
        if(!(mask[h]&(1<<(6-ne[h]))))continue;
        for(int i=0;i<4;i++){
            if(i+ne[h]>=0&&(mask[h]>>(7+i)&1))ints[h]|=1<<i;
            if(i+ne[1-h]>=0&&(mask[h]>>(3-i)&1))ints[1-h]|=1<<i;
        }
    }
    for(int h:{0,1})if((mask[h]&(1<<(6-ne[h])))&&__builtin_popcount(ints[h])>=3)ints[h]=15;
    for(int h:{0,1}){
        if(!(mask[h]&(1<<(6-ne[h]))))continue;
        for(int i=0;i<11;i++){
           if(mask[h]>>i&1)continue;
           if(i<4&&!(ints[1-h]>>(3-i)&1))continue;
           if(i>6&&!(ints[h]>>(i-7)&1))continue;
           auto e=sides[h].t[i];
           if(i<6-ne[h]){if(!p.add(F()-e.r))return false;}
           else if(!p.add(e.l-sides[h].S))return false;
        }
    }
    return test(p,gaps);
}
int initial=0;
void solve(int h,LP& p,Gaps& gaps);

// Traverse every subsequence of a shuffle of the two ordered lists.
// No interval skipped on one side is charged to the other.
// The prefix and suffix bounds use only the maximum number of available sites.
void walk(int h,LP& p,Gaps& gaps,int a,int b,Seg last,int cap,int remain){
    auto &s=sides[h];
    if(!p.possible(F(cap+remain+lim)-s.S))return;
    if(p.possible(F(cap+lim)-s.S)){
        LP q(p);if(q.add(F(cap+lim)-s.S)&&q.add(last.r+lim-s.S)){
            depthct[h]++;
            gaps.push_back({last.r,s.S,h,-1});
            if(h==initial){if(refine(q,gaps))solve(1-h,q,gaps);}
            else {pairs++;if(phase_check(q,gaps)){
                    if(++refines<=3){for(int i=0;i<N;i++)cerr<<q.rows[i][N]<<"/"<<q.d<<" ";cerr<<endl;}
                }}
            gaps.pop_back();
        }}
    for(int group=0;group<2;group++){
        int rest=remain;
        for(int i=group?b:a;i<(group?13:11);i++){
            Seg e=s.t[i];
            if(!p.possible(F(cap+rest+lim)-s.S))break;
            rest-=e.len;
            if(!p.possible(e.r-1)||!p.possible(F(s.S-1)-e.l)||!p.possible(last.r+lim-e.l))continue;
            tried[h]++;LP q(p);
            if(!group&&a>0&&i>a&&((a==5)||(a==6)||(a==4&&i==5)))continue;
            if(!q.add(e.r-1)||!q.add(F(s.S-1)-e.l)||!q.add(last.r+lim-e.l)||
            !q.add(e.r+rest+lim-s.S)||!q.add(F(cap+lim)-e.l))continue;
            if(last.id>=0&&(last.id>=11||i>=11)&&(!q.add(e.l-last.l)||!q.add(e.r-last.r)))continue;
            gaps.push_back({last.r,e.l,h,i});
            walk(h,q,gaps,group?a:i+1,group?i+1:b,e,cap+e.len,rest);
            gaps.pop_back();
        }
    }
}
void solve(int h,LP& p,Gaps& gaps){
    walk(h,p,gaps,0,11,{0,0,0,-1},0,14*m-1);
}
// pattern -1: one inner extra on each side. 0: both positive.
// 1..7: bit j says that the (j+1)st smallest of the four
// negative extreme magnitudes belongs to the progression.
int main(int argc,char**argv){
    if(argc!=5&&argc!=6)return 2;
    int r=atoi(argv[1]),s=atoi(argv[2]);pattern=atoi(argv[3]);initial=atoi(argv[4]);
    if(min(r,s)<10||max(r,s)>60||pattern< -1||pattern>7||initial<0||initial>1)return 2;
    shift=pattern<0?0:__builtin_popcount(pattern);
    interleaved=pattern>0&&pattern!=(1<<shift)-1;
    ne[0]=pattern<0?1:2+shift;ne[1]=2-ne[0];
    jointDepth=shift?3:(pattern<0?(r==31?6:-1):(abs(r-s)<=6?6:-1));
    m=r+s+1+shift;
    int col=0;
    for(int i=0;i<2;i++){
        F x(i?s+(interleaved?0:shift):r);
        for(int j=0;j<4+ne[i];j++){
            x[col++]=1; x=x+(j<ne[i]); a[i][j]=x;
        }
    }
    build(0,r,s);build(1,s,r);
    LP q;Gaps gs;
    if(!q.add(F(14*m-1+lim)-sides[0].S)||!q.add(F(14*m-1+lim)-sides[1].S))abort();
    if(interleaved)for(int j=0;j<3;j++)if(!q.add(extreme[1][j+1]-extreme[1][j]))abort();
    bool control=argc==6;
    if(control){
        int p1[]={0,62,62,62,496,0,62,62,62,496},p2[]={0,0,62,62,62,496,62,62,62,496};
        if(!((pattern==-1&&r==30&&s==30)||(pattern==0&&r==29&&s==31)))return 2;
        for(int j=0;j<10;j++){
            F x(pattern<0?-p1[j]:-p2[j]); x[j]=1;
            if(!q.add(x)||!q.add(F()-x))abort();
        }
    }
    solve(initial,q,gs);
    cout<<r<<","<<s<<","<<pattern<<","<<initial<<","<<depthct[initial]<<","<<pairs<<","<<refines<<","<<pivots<<endl;
    return (refines>0)==control?0:1;
}
