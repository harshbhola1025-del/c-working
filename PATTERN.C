#include<stdio.h>
int main(){
int n,i,j;char m='A';
printf("enter the num:");
// SECURITY: Validate scanf return value to prevent use of uninitialized variables if parsing fails
if (scanf("%d",&n) != 1) {
printf("Invalid input\n");
return 1;}
// SECURITY: Enforce bounds checking to prevent resource exhaustion (DoS) and potential char overflow
if (n < 1 || n > 26) {
printf("Invalid bounds\n");
return 1;}
for(i=1;i<=n;i++){
for(j=1;j<=n;j++){
if(j>=i){
printf("%c ",m);
m++;}
else{
printf(" ");}}
printf("\n");}
return 0;}