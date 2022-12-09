#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <netdb.h>
#include <netinet/in.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <ctype.h>
#include "vjesaloProtokol.h"

void obradiIGRAJ(int sock);
//void obradiUZMI( int sock );
//void obradiKOLIKO( int sock );
//void obradiBOK( int sock );

int main(int argc, char ** argv) {
  //skupi podatke
  if (argc != 3)
    error2("Upotreba: %s IP-adresa port\n", argv[0]);

  char dekadskiIP[20];
  strcpy(dekadskiIP, argv[1]);
  int port;
  sscanf(argv[2], "%d", & port);

  // socket...
  //uvijek isto
  int mojSocket = socket(PF_INET, SOCK_STREAM, 0);
  //ako nije uspjelovraca -1 (pise na salabahteru)
  if (mojSocket == -1)
    myperror("socket");

  // connect...
  //alociramo
  struct sockaddr_in adresaServera;
  //popunimo sve iz saabahtera
  adresaServera.sin_family = AF_INET;
  adresaServera.sin_port = htons(port);
  if (inet_aton(dekadskiIP, & adresaServera.sin_addr) == 0)
    error2("%s nije dobra adresa!\n", dekadskiIP);
  memset(adresaServera.sin_zero, '\0', 8);
  //kad popunimo sockaddr_in mozemo pozvat connect
  printf("probamo se spojiti\n");

  if (connect(mojSocket,
      (struct sockaddr * ) & adresaServera,
      sizeof(adresaServera)) == -1)
    myperror("connect");

  //PRIMIMO PRVU RIJEC
  int vrstaPoruke;
  char * odgovor;
  char * zadana_rijec = malloc(20 * sizeof(char));
  int preostaloPokusaja;
  if (primiPoruku(mojSocket, & vrstaPoruke, & odgovor) <= 0)
    error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

  if (vrstaPoruke != ZAPOCNI_S)
    error1("Doslo je do pogreske u komunikaciji sa serverom (nije poslao rijec)...\n");

  if (sscanf(odgovor, "%s %d", zadana_rijec, & preostaloPokusaja) != 2)
    error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

  printf("\n%s...preostalo je %d pokusaja\n", zadana_rijec, preostaloPokusaja);

  int duljina = strlen(zadana_rijec);
  int nepoznata_slova;

  do {
    obradiIGRAJ(mojSocket);

    //OCEKUJEMO NOVU RIJEC
    if (primiPoruku(mojSocket, & vrstaPoruke, & odgovor) <= 0)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

    if (vrstaPoruke != IGRAJ_S)
      error1("Doslo je do pogreske u komunikaciji sa serverom (nije poslao rijec)...\n");

    if (sscanf(odgovor, "%s %d", zadana_rijec, & preostaloPokusaja) != 2)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

    printf("\n%s...preostalo je %d pokusaja\n", zadana_rijec, preostaloPokusaja);

    nepoznata_slova = 0;

	//ima li jos nepoznatih slova?
    for (int i = 0; i <= duljina; i++) {
      if (zadana_rijec[i] == '?') nepoznata_slova++;
    }
  } while (nepoznata_slova != 0 && preostaloPokusaja > 0);


  //igra je gotova, ocekivati rang ljestvicu


	//primi rang
    if (primiPoruku(mojSocket, & vrstaPoruke, & odgovor) <= 0)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

    if (vrstaPoruke != RANG_S)
      error1("Doslo je do pogreske u komunikaciji sa serverom (nije poslao rijec)...\n");
	int rang;
    if (sscanf(odgovor, "%d", & rang) != 1)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");
	//primi broj odigranih partija
	if (primiPoruku(mojSocket, & vrstaPoruke, & odgovor) <= 0)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

    if (vrstaPoruke != RANG_S)
      error1("Doslo je do pogreske u komunikaciji sa serverom (nije poslao rijec)...\n");

	int odigranoPartija;
    if (sscanf(odgovor, "%d", & odigranoPartija) != 1)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

	//ocitavamo i ispisujemo rang ljestvicu
	printf("\n\n  RANG LJESTVICA:\n");
	for(int i=1; i<=odigranoPartija ;i++){
	//je li zavrsio igru?
	if (primiPoruku(mojSocket, & vrstaPoruke, & odgovor) <= 0)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

    if (vrstaPoruke != RANG_S)
      error1("Doslo je do pogreske u komunikaciji sa serverom (nije poslao rijec)...\n");

	int zavrsio_igru;
    if (sscanf(odgovor, "%d", & zavrsio_igru) != 1)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");
	//koliko mu je preostalo pokusaja?
	if (primiPoruku(mojSocket, & vrstaPoruke, & odgovor) <= 0)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

    if (vrstaPoruke != RANG_S)
      error1("Doslo je do pogreske u komunikaciji sa serverom (nije poslao rijec)...\n");

	int preostalo_pokusaja;
    if (sscanf(odgovor, "%d", & preostalo_pokusaja) != 1)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");
	//koliko mu je ostalo neotkrivenih slova?
	if (primiPoruku(mojSocket, & vrstaPoruke, & odgovor) <= 0)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

    if (vrstaPoruke != RANG_S)
      error1("Doslo je do pogreske u komunikaciji sa serverom (nije poslao rijec)...\n");

	int neotkriveno_slova;
    if (sscanf(odgovor, "%d", & neotkriveno_slova) != 1)
      error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

		//ispisujemo
		if(i == rang)printf("*");
		printf("%d. mjesto: igra predena(%d), ostalo pokusaja(%d), slova koja su ostala neotkrivena(%d)\n\n",
				i, zavrsio_igru, preostalo_pokusaja, neotkriveno_slova);
	}


  close(mojSocket);

  free(odgovor);
  free(zadana_rijec);

  return 0;
}

void obradiIGRAJ(int sock) {
  //SALJEMO SLOVO
  char slovo;
  printf("Izaberi slovo: ");
  // u petlji trazimo
  while (1) {
    scanf(" %c", & slovo);
    slovo = toupper(slovo);
    if (slovo < 'A' || slovo > 'Z' /*|| strlen(slovo)!=1*/ ) {
      printf("Unesi slovo A-Z!\n");
    } else break;
  }

  posaljiPoruku(sock, IGRAJ, (const char * ) & slovo);
  char * odgovor;
  //OCEKUJEMO ODGOVOR OK
  int vrstaPoruke;
  if (primiPoruku(sock, & vrstaPoruke, & odgovor) != OK)
    error1("Doslo je do pogreske u komunikaciji sa serverom...\n");

  if (vrstaPoruke != ODGOVOR)
    error1("Doslo je do pogreske u komunikaciji sa serverom (nije poslao ODGOVOR)...\n");

  if (strcmp(odgovor, "OK") != 0)
    printf("Greska: %s\n", odgovor);
  else
    printf("OK\n");
  free( odgovor );
}