/* Implementacija algoritma za poravnavanje nizova
 * Seminar iz kolegija Oblikovanje i analiza algoritama
 *
 * Andrija Đurđević
 * 10.1.2023
 */
#include <iostream>
#include <string>

using namespace std;

//slijedece varijable se smatraju INPUT-om algoritma
string prvaRijec = "ANALIZA ALGORITAMA";
string drugaRijec = "KATALIZAGODINAMA";
int cijenaNedostajeceg = 2;
int cijenaNeodgovarajuceg = 3;

const char praznina = '-';

//funkcija koja ce vratiti cijenu optimalnog poravnavanja te dva stringa s odgovarajucim optimalnim
//poravnanjima rijeci
int optimalno_poravnanje(string prviPodstring, string drugiPodstring, string& prviPoravnan, string& drugiPoravnan){

    int prvaDuljina = prviPodstring.length();
    int drugaDuljina = drugiPodstring.length();

    int tablica[prvaDuljina + 1][drugaDuljina + 1];

    //inicijalizacija
    for(int i=0; i <= drugaDuljina ;i++){
        tablica[0][i] = i * cijenaNedostajeceg;
    }
    for(int i=0; i <= prvaDuljina ;i++){
        tablica[i][0] = i * cijenaNedostajeceg;
    }
    //ispunjujemo ostatak tablice po rekurziji
    for(int i=1; i <= prvaDuljina ;i++){
        for(int j=1; j <= drugaDuljina ;j++){
            if(prviPodstring[i-1] == drugiPodstring[j-1]){
                if((tablica[i-1][j-1]) <= (tablica[i-1][j] + cijenaNedostajeceg)
                    && (tablica[i-1][j-1]) <= (tablica[i][j-1] + cijenaNedostajeceg)){
                    tablica[i][j] = tablica[i-1][j-1];
                }
                else if(tablica[i][j-1] <= tablica[i-1][j])
                    tablica[i][j] = tablica[i][j-1] + cijenaNedostajeceg;
                else 
                    tablica[i][j] = tablica[i-1][j] + cijenaNedostajeceg;
            }
            else{
                if((tablica[i-1][j-1] + cijenaNeodgovarajuceg) <= (tablica[i-1][j] + cijenaNedostajeceg)
                    && (tablica[i-1][j-1] + cijenaNeodgovarajuceg) <= (tablica[i][j-1] + cijenaNedostajeceg)){
                    tablica[i][j] = tablica[i-1][j-1] + cijenaNeodgovarajuceg;
                }
                else if(tablica[i][j-1] <= tablica[i-1][j])
                    tablica[i][j] = tablica[i][j-1] + cijenaNedostajeceg;
                else 
                    tablica[i][j] = tablica[i-1][j] + cijenaNedostajeceg;
            }
        }
    }
    //ispunili smo tablicu, sada moramo konstruirati optimalnu rijec (od kraja)
    int i = prvaDuljina;
    int j = drugaDuljina;
    while(1){
        if(i == 0 && j == 0){
            break;
        }
        else if(i == 0){
            prviPoravnan.insert(0, 1, praznina);
            drugiPoravnan.insert(0, 1, drugiPodstring[j-1]);
            j--;
            continue;
        }
        else if(j == 0){
            prviPoravnan.insert(0, 1, prviPodstring[i-1]);
            drugiPoravnan.insert(0, 1, praznina);
            i--;
            continue;
        }


        if(prviPodstring[i-1] == drugiPodstring[j-1]){
            if((tablica[i-1][j-1]) <= (tablica[i-1][j] + cijenaNedostajeceg)
            && (tablica[i-1][j-1]) <= (tablica[i][j-1] + cijenaNedostajeceg)){
                prviPoravnan.insert(0, 1, prviPodstring[i-1]);
                drugiPoravnan.insert(0, 1, drugiPodstring[j-1]);
                i--;
                j--;
            }
            else if(tablica[i][j-1] <= tablica[i-1][j]){
                prviPoravnan.insert(0, 1, praznina);
                drugiPoravnan.insert(0, 1, drugiPodstring[j-1]);
                j--;
            }
            else{
                prviPoravnan.insert(0, 1, prviPodstring[i-1]);
                drugiPoravnan.insert(0, 1, praznina);
                i--;
            }
        }
        else{
            if((tablica[i-1][j-1] + cijenaNeodgovarajuceg) <= (tablica[i-1][j] + cijenaNedostajeceg)
                && (tablica[i-1][j-1] + cijenaNeodgovarajuceg) <= (tablica[i][j-1] + cijenaNedostajeceg)){
                prviPoravnan.insert(0, 1, prviPodstring[i-1]);
                drugiPoravnan.insert(0, 1, drugiPodstring[j-1]);
                i--;
                j--;
            }
            else if(tablica[i][j-1] <= tablica[i-1][j]){
                prviPoravnan.insert(0, 1, praznina);
                drugiPoravnan.insert(0, 1, drugiPodstring[j-1]);
                j--;
            }
            else {
                prviPoravnan.insert(0, 1, prviPodstring[i-1]);
                drugiPoravnan.insert(0, 1, praznina);
                i--;
            }
        }
    }
    return tablica[prvaDuljina][drugaDuljina];
}

//trazimo koordinatu iz retku kroz koju prolazi optimalno rjesenje
int pronadi_koordinatu(int redak, string prviPodstring, string drugiPodstring){

    int zadnjiRedGore[drugiPodstring.length() + 1];
    int zadnjiRedDolje[drugiPodstring.length() + 1];
    int noviRed[drugiPodstring.length() + 1];

    //inicijalizacija prvog retka
    for(int i = 0; i <= drugiPodstring.length() ;i++){
        zadnjiRedGore[i] = cijenaNedostajeceg*i;
    }
    //trazimo duljine najkraceg puta od pocetka tablice do trazenog retka
    for(int i = 1; i <= redak ;i++){
        //inicijalizacija prvog elementa u novom retku
        noviRed[0] = cijenaNedostajeceg*i;
        for(int j = 1; j <= drugiPodstring.length() ;j++){
            if(prviPodstring[i-1] == drugiPodstring[j-1]){
                if((zadnjiRedGore[j-1]) <= (zadnjiRedGore[j] + cijenaNedostajeceg)
                    && (zadnjiRedGore[j-1]) <= (noviRed[j-1] + cijenaNedostajeceg)){
                    noviRed[j] = zadnjiRedGore[j-1];
                }
                else if(noviRed[j-1] <= zadnjiRedGore[j])
                    noviRed[j] = noviRed[j-1] + cijenaNedostajeceg;
                else 
                    noviRed[j] = zadnjiRedGore[j] + cijenaNedostajeceg;
            }
            else{
                if((zadnjiRedGore[j-1] + cijenaNeodgovarajuceg) <= (zadnjiRedGore[j] + cijenaNedostajeceg)
                    && (zadnjiRedGore[j-1] + cijenaNeodgovarajuceg) <= (noviRed[j-1] + cijenaNedostajeceg)){
                    noviRed[j] = zadnjiRedGore[j-1] + cijenaNeodgovarajuceg;
                }
                else if(noviRed[j-1] <= zadnjiRedGore[j])
                    noviRed[j] = noviRed[j-1] + cijenaNedostajeceg;
                else 
                    noviRed[j] = zadnjiRedGore[j] + cijenaNedostajeceg;
            }
        }
        //zapamti konstruiran redak
        for(int k = 0; k <= drugiPodstring.length() ;k++){
            zadnjiRedGore[k] = noviRed[k];
        }
    }
    
    //istim postupkom trazimo cijene od kraja tablice do zadanog retka
    for(int i = drugiPodstring.length(); i >= 0 ;i--){
        zadnjiRedDolje[i] = cijenaNedostajeceg*(drugiPodstring.length() - i);
    }
    for(int i = prviPodstring.length() - 1; i >= redak ;i--){
        noviRed[drugiPodstring.length()] = cijenaNedostajeceg*(drugiPodstring.length() - i);
        for(int j = drugiPodstring.length() - 1; j >= 0 ;j--){
            if(prviPodstring[i] == drugiPodstring[j]){
                if((zadnjiRedDolje[j+1]) <= (zadnjiRedDolje[j] + cijenaNedostajeceg)
                    && (zadnjiRedDolje[j+1]) <= (noviRed[j+1] + cijenaNedostajeceg)){
                    noviRed[j] = zadnjiRedDolje[j+1];
                }
                else if(noviRed[j+1] <= zadnjiRedDolje[j])
                    noviRed[j] = noviRed[j+1] + cijenaNedostajeceg;
                else 
                    noviRed[j] = zadnjiRedDolje[j] + cijenaNedostajeceg;
            }
            else{
                if((zadnjiRedDolje[j+1] + cijenaNeodgovarajuceg) <= (zadnjiRedDolje[j] + cijenaNedostajeceg)
                    && (zadnjiRedDolje[j+1] + cijenaNeodgovarajuceg) <= (noviRed[j+1] + cijenaNedostajeceg)){
                    noviRed[j] = zadnjiRedDolje[j+1] + cijenaNeodgovarajuceg;
                }
                else if(noviRed[j+1] <= zadnjiRedDolje[j])
                    noviRed[j] = noviRed[j+1] + cijenaNedostajeceg;
                else 
                    noviRed[j] = zadnjiRedDolje[j] + cijenaNedostajeceg;
            }
        }
        //spremi konstruiran redak
        for(int k = 0; k <= drugiPodstring.length() ;k++){
            zadnjiRedDolje[k] = noviRed[k];
        }
    }

   //prodi kroz konstruirane redove i nadi indeks s najmanjom sumom cijena
   int index = 0;
   int vrijednost = (zadnjiRedGore[0] + zadnjiRedDolje[0]);
   for(int i = 0; i <= drugiPodstring.length() ;i++){
        if(vrijednost > (zadnjiRedGore[i] + zadnjiRedDolje[i])){
            vrijednost = (zadnjiRedGore[i] + zadnjiRedDolje[i]);
            index = i;
        }
    }

    //vraca indeks znaka u rijeci
    return index;
}

//podijeli-pa-vladaj
int razdjeljavanje_problema(string prviPodstring, string drugiPodstring, string& prviPoravnan, string& drugiPoravnan){

    int cijena = 0;

    if(prviPodstring.length() <= 2 || drugiPodstring.length() <= 2 ){
        cijena = optimalno_poravnanje(prviPodstring,drugiPodstring, prviPoravnan, drugiPoravnan);
        return cijena;
    }

    //biranje retka i trazenje indeksa
    int razdjeljak_q = (prviPodstring.length() + 1)/ 2;
    int razdjeljak_p = pronadi_koordinatu(razdjeljak_q, prviPodstring, drugiPodstring);
    
    //! obilazak stabla unazad
    cijena += razdjeljavanje_problema(prviPodstring.substr(razdjeljak_q), drugiPodstring.substr(razdjeljak_p)
                        , prviPoravnan, drugiPoravnan);


    cijena += razdjeljavanje_problema(prviPodstring.substr(0, razdjeljak_q), drugiPodstring.substr(0, razdjeljak_p)
                        , prviPoravnan, drugiPoravnan);

    return cijena;
}

//predimo na main funkciju
int main(){

    string prvi;
    string drugi;

    /*pozivom funkcije  optimalno_poravnanje  s istim argumentima mozemo dobiti rjesenje problema
     *u prostornoj slozenosti O(m*n)
     */
    int cijena = razdjeljavanje_problema(prvaRijec, drugaRijec, prvi, drugi);

    cout<<"Cijena poravnanaja je: "<<cijena<<"."<<endl;
    cout<<prvi<<endl;
    cout<<drugi<<endl;
    cout<<endl;

    return 0;
}