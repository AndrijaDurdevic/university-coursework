#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <netdb.h>
#include <netinet/in.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <pthread.h>
#include "vjesaloProtokol.h"

void * komunicirajSaKlijentom(void * parametar);
void obradiZAPOCNI(int sock);
int obradiIGRAJ(void * parametar, char * poruka);
void obradiRANGLISTA( int sock, int rang);
//sve sta treba od varijabli

#define MAXDRETVI 3

typedef struct {
  int commSocket;
  int indexDretve;
  int preostaloPokusaja;
  char pokusaji[32];
}
komunicirajSaKlijentom__parametar;

typedef struct rezultat{
	int zavrsio_igru;
	int preostalo_pokusaja;
	int neotkriveno_slova;
	struct rezultat* sljedeci;
}rezultat;

rezultat* rangLista;
int odigranoPartija = 0;

int aktivneDretve[MAXDRETVI] = {0};

//treba biti <=9
const int brojPokusaja = 5;

komunicirajSaKlijentom__parametar parametarDretve[MAXDRETVI];

pthread_mutex_t lokot_aktivneDretve = PTHREAD_MUTEX_INITIALIZER;

#define rijec "GVARDIOL"

int duljina_rijeci = strlen(rijec);

void krajKomunikacije( void *parametar)
{
	komunicirajSaKlijentom__parametar *param = (komunicirajSaKlijentom__parametar *) parametar;
	int commSocket  = param->commSocket;
	int indexDretve = param->indexDretve;

	printf( "Kraj komunikacije s [socket=%d]... \n", indexDretve );

	pthread_mutex_lock( &lokot_aktivneDretve );
	aktivneDretve[ indexDretve ] = 2;
	pthread_mutex_unlock( &lokot_aktivneDretve );

	close( commSocket );
}

int usporediRezultate(rezultat* A, rezultat* B){
		//samo je A zavrsio
		if(A->zavrsio_igru==1 && B->zavrsio_igru==0){
			return 1;
		}
		//oba su zavrsila, usporedujemo preostale pokusaje
		else if(A->zavrsio_igru==1 && B->zavrsio_igru==1 && A->preostalo_pokusaja > B->preostalo_pokusaja){
			return 1;
		}
		//niti jedan nije zavrsio, A ima manje nepogodenih slova
		else if(A->zavrsio_igru==0 && B->zavrsio_igru==0 && A->neotkriveno_slova < B->neotkriveno_slova){
			return 1;
		}
		//A ima manji rang od B
		else{
			return 0;
		}
}
/*
void ispisiRangListu(int rang){
	int pozicija=1;
	for(rezultat* trenutni = rangLista->sljedeci; trenutni != NULL ; trenutni = trenutni->sljedeci){
		if(pozicija == rang)printf("*");
		printf("%d. mjesto: igra predena(%d), ostalo pokusaja(%d), slova koja su ostala neotkrivena(%d)\n\n",
				pozicija++, trenutni->zavrsio_igru, trenutni->preostalo_pokusaja, trenutni->neotkriveno_slova);
	}
}*/


//ulaz npr ./vjesaloServer 54321
int main(int argc, char ** argv) {

  rangLista=malloc(sizeof(rezultat));
  if (argc != 2)
    error2("Upotreba: %s port\n", argv[0]);

  int port;
  sscanf(argv[1], "%d", & port);

  // socket...
  //uvijek isto
  int listenerSocket = socket(PF_INET, SOCK_STREAM, 0);
  if (listenerSocket == -1)
    myperror("socket");

  // bind...
  struct sockaddr_in mojaAdresa;
  //cini se uvijek isto, treba stavit svoj port
  mojaAdresa.sin_family = AF_INET;
  mojaAdresa.sin_port = htons(port);
  mojaAdresa.sin_addr.s_addr = INADDR_ANY;
  memset(mojaAdresa.sin_zero, '\0', 8);

  if (bind(listenerSocket,
      (struct sockaddr * ) & mojaAdresa,
      sizeof(mojaAdresa)) == -1)
    myperror("bind");

  // listen
  if (listen(listenerSocket, 10) == -1)
    myperror("listen");

  // ovo mozemo bolje rijesiti i pomocu liste dretvi, ali dobro...
  pthread_t dretve[10];

  // accept
  while (1) {
    //alociramo pa se kasnije popuni u accept
    struct sockaddr_in klijentAdresa;
    int lenAddr = sizeof(klijentAdresa);

    //prihvati se veza i sazna se klijent socket
    int commSocket = accept(listenerSocket,
      (struct sockaddr * ) & klijentAdresa, &
      lenAddr);

    if (commSocket == -1)
      myperror("accept");

    char * dekadskiIP = inet_ntoa(klijentAdresa.sin_addr);
    printf("Prihvatio konekciju od %s [socket=%d]\n", dekadskiIP, commSocket);

    //trazimo dretvu koja nije zauzeta
    pthread_mutex_lock( & lokot_aktivneDretve);
    int i, indexNeaktivne = -1;
    for (i = 0; i < MAXDRETVI; ++i)
      if (aktivneDretve[i] == 0)
        indexNeaktivne = i;
      else if (aktivneDretve[i] == 2) {
      pthread_join(dretve[i], NULL);
      aktivneDretve[i] = 0;
      indexNeaktivne = i;
    }

    if (indexNeaktivne == -1) {
      close(commSocket); // nemam vise dretvi...
      printf("--> ipak odbijam konekciju jer nemam vise dretvi.\n");
    } else {
      aktivneDretve[indexNeaktivne] = 1;
      parametarDretve[indexNeaktivne].commSocket = commSocket;
      parametarDretve[indexNeaktivne].indexDretve = indexNeaktivne;
      parametarDretve[indexNeaktivne].preostaloPokusaja = brojPokusaja;
      memset(parametarDretve[indexNeaktivne].pokusaji, '\0', 32);
      printf("--> koristim dretvu broj %d.\n", indexNeaktivne);

      pthread_create( &
        dretve[indexNeaktivne], NULL,
        komunicirajSaKlijentom, & parametarDretve[indexNeaktivne]);
    }
    pthread_mutex_unlock( & lokot_aktivneDretve);
  }
  return 0;
}

void * komunicirajSaKlijentom(void * parametar) {

  komunicirajSaKlijentom__parametar * param = (komunicirajSaKlijentom__parametar * ) parametar;
  int commSocket = param->commSocket;

  int vrstaPoruke, gotovo = 0, brojSlova;
  char * poruka;

  //pocinje sa slanjem poruke i onda primi novu poruku(slovo)
  // nakon prekida pita ime i salje rang listu
  obradiZAPOCNI(commSocket);

  do {
    if (primiPoruku(commSocket, & vrstaPoruke, & poruka) != OK) {
      printf("Greska u komunikaciji sa klijentom [socket=%d]...\n", commSocket);
      gotovo = 1;
      continue;
    }
    posaljiPoruku(commSocket, ODGOVOR, "OK");
	brojSlova = obradiIGRAJ(parametar, poruka);
    if (brojSlova == 0)
      gotovo = 1;

  } while (gotovo == 0 && (param->preostaloPokusaja) > 0);
  rezultat* novi = malloc(sizeof(rezultat));

  odigranoPartija++;

  if(brojSlova == 0) novi->zavrsio_igru = 1;
  else novi->zavrsio_igru = 0;
  novi->neotkriveno_slova = brojSlova;
  novi->preostalo_pokusaja = param->preostaloPokusaja;

  int rang = 1;
  if(odigranoPartija==1){
	rangLista->sljedeci	= novi;
  }
  else{
	rezultat* trenutni;
	for(trenutni = rangLista; trenutni->sljedeci != NULL ; trenutni = trenutni->sljedeci){
		if(usporediRezultate(trenutni->sljedeci, novi)){
			rang++;
			continue;
		}
		else{
			novi->sljedeci = trenutni->sljedeci;
			trenutni->sljedeci = novi;
			break;
		}

	}
	//provjeri jesmo li dosli do kraja liste
	if(trenutni->sljedeci == NULL){
		trenutni->sljedeci = novi;
	}
	}
 
  //sad smo konstruirali listu, vrijeme da ju posaljemo kao poruku 
  obradiRANGLISTA(commSocket, rang);

  krajKomunikacije(parametar);
}

void obradiZAPOCNI(int sock) {
  char za_poslat[50]; // = malloc((duljina_rijeci+3)*sizeof(char));
  char samo_upitnici[duljina_rijeci + 2];
  memset(samo_upitnici, '?', duljina_rijeci);
  sprintf(za_poslat, "%s %c", samo_upitnici, '0' + brojPokusaja);
  posaljiPoruku(sock, ZAPOCNI_S, za_poslat);
}

int obradiIGRAJ(void * parametar, char * poruka) {

  komunicirajSaKlijentom__parametar * param = (komunicirajSaKlijentom__parametar * ) parametar;
  int commSocket = param->commSocket;

  char slovo = poruka[0];
  int j;
  int sadrzano = 0;
  for (j = 0; param->pokusaji[j] != '\0'; j++) {
    if (param->pokusaji[j] == slovo) {
		sadrzano = 1;
    }
  }

  //dodali smo slovo medu pokusaje:
  param->pokusaji[j] = slovo;

  //PROVJERA JE LI SLOVO U RIJECI
  sadrzano = 0;
  for (int i = 0; i <= duljina_rijeci; ++i) {
    if (rijec[i] == slovo) {
      sadrzano = 1;
      break;
    }
  } 

  if (sadrzano == 0) {
	(param->preostaloPokusaja)=(param->preostaloPokusaja)-1;
  }

  //formiraj rijec - za svako slovo prodi po pokusajima i ako se podudara s nekim stavi ga
  //inace dodaj upitnik
  char rijec_za_poslat[duljina_rijeci + 3];
  int ima_upitnika = 0;
  for (int i = 0; i < duljina_rijeci; ++i) {
    int ispisano = 0;
    for (j = 0; param->pokusaji[j] != '\0'; j++) {
      //trazimo koja slova su pogodena
      if (rijec[i] == param->pokusaji[j]) {
        rijec_za_poslat[i] = rijec[i];
        ispisano = 1;
      }
    }
    if (ispisano == 0) {
      rijec_za_poslat[i] = '?';
      ima_upitnika++;
    }
  }

  rijec_za_poslat[duljina_rijeci] = '\0';

  int preostaloPokusaja = param->preostaloPokusaja;

  rijec_za_poslat[duljina_rijeci] = ' ';
  rijec_za_poslat[duljina_rijeci+1] = '0'+preostaloPokusaja;
  rijec_za_poslat[duljina_rijeci+2] = '\0';

  posaljiPoruku(commSocket, IGRAJ_S, rijec_za_poslat);

  return ima_upitnika;
}


void obradiRANGLISTA( int sock, int rang)
{
//saljemo u sljedecem redosljedu: rang, broj odigranih partija, za svaki od njih po redu -zavrsio_igru,preostalo_pokusaja,neotkriveno_slova
  char* rang_s = malloc(sizeof(char)*10);
  char* odigranoPartija_s = malloc(sizeof(char)*10);

  sprintf(rang_s,"%d",rang);
  posaljiPoruku(sock, RANG_S, rang_s);
  sprintf(odigranoPartija_s,"%d", odigranoPartija);
  posaljiPoruku(sock, RANG_S, odigranoPartija_s);
  	  char* zavrsio_igru = malloc(sizeof(char)*10);
  	  char* preostalo_pokusaja = malloc(sizeof(char)*10);
  	  char* neotkriveno_slova = malloc(sizeof(char)*10);

  for(rezultat* trenutni = rangLista->sljedeci; trenutni != NULL ; trenutni = trenutni->sljedeci){
	  sprintf(zavrsio_igru,"%d",trenutni->zavrsio_igru);
	  posaljiPoruku(sock, RANG_S, zavrsio_igru);
	  sprintf(preostalo_pokusaja,"%d",trenutni->preostalo_pokusaja);
  	  posaljiPoruku(sock, RANG_S, preostalo_pokusaja);
	  sprintf(neotkriveno_slova,"%d",trenutni->neotkriveno_slova);
  	  posaljiPoruku(sock, RANG_S, neotkriveno_slova);

  }
  }