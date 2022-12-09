#ifndef __SKLADISTEPROTOCOL_H_
#define __SKLADISTEPROTOCOL_H_

#define ZAPOCNI_S       1
#define IGRAJ           2
#define IGRAJ_S         3
#define RANG_S          7
#define ODGOVOR         9

// ovo ispod koriste i klijent i server, pa moze biti tu...
#define OK      1
#define NIJEOK  0

int primiPoruku( int sock, int *vrstaPoruke, char **poruka );
int posaljiPoruku( int sock, int vrstaPoruke, const char *poruka );

#define error1( s ) { printf( s ); exit( 0 ); }
#define error2( s1, s2 ) { printf( s1, s2 ); exit( 0 ); }
#define myperror( s ) { perror( s ); exit( 0 ); }

#endif
