#include<stdio.h>
int main(){
int n,i,j;char m='A';
printf("enter the num:");
scanf("%d",&n);
for(i=1;i<=n;i++){
for(j=1;j<=n;j++){
if(j>=i){
printf("%c ",m);
m++;}
else{
printf(" ");}}
printf("\n");}
return 0;}