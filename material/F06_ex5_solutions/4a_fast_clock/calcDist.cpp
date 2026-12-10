// calcDist.cpp -- hardware kernel (top function: calcDistancesHW)
// Ερώτημα 4α. Ίδιος κώδικας με το ερώτημα 2, αλλάζει μόνο το ρολόι (αναζήτηση από 400 MHz προς τα κάτω).
// Ο κώδικας 02 των καθηγητών (τύπος DTYPE1 = ap_ufixed) με τα ίδια pragmas
// που καταλήξαμε στο 1Γ (σχέδιο D7). Οι τιμές INT_BITS=10 και DEC_BITS=2 είναι στο calcDist.h.

#include <math.h>
#include "calcDist.h"

void calcDistancesHW(float *data_hw, float *dists_hw)
{

//  the depth below fixes that so C/RTL co-simulation transfers the whole array)
#pragma HLS INTERFACE mode=m_axi port=data_hw  offset=slave bundle=gmem depth=32768 max_widen_bitwidth=128
#pragma HLS INTERFACE mode=m_axi port=dists_hw offset=slave bundle=gmem depth=1024  max_widen_bitwidth=128
#pragma HLS INTERFACE mode=s_axilite port=return

	DTYPE1 data_hw_tmp[MOVIES_NUM][USERS_NUM];
#pragma HLS array_partition variable=data_hw_tmp type=complete dim=2
	DTYPE1 movie_tmp[USERS_NUM];
#pragma HLS array_partition variable=movie_tmp type=complete

	float dists_hw_tmp[MOVIES_NUM];
#pragma HLS array_partition variable=dists_hw_tmp type=cyclic factor=4

	int i, j;

LOAD_DATA_HW_TMP:
	for (i = 0; i < MOVIES_NUM; i++) {
		for (j = 0; j < USERS_NUM; j++) {
#pragma HLS pipeline II=1
#pragma HLS unroll factor=4
			data_hw_tmp[i][j] = data_hw[i * USERS_NUM + j];
		}
	}

LOAD_MOVIE_TMP:
	for (i = 0; i < USERS_NUM; i++){
#pragma HLS pipeline II=1
		movie_tmp[i] = data_hw_tmp[MOVIE_ID][i];
	}

	DTYPE1 sum, diff;
COMPUTE_DISTS:
	for (i = 0; i < MOVIES_NUM; i++) {
#pragma HLS pipeline II=1
		sum = (DTYPE1)0.0;
		diff = (DTYPE1)0.0;
		for (j = 0; j < USERS_NUM; j++) {
			diff = (data_hw_tmp[i][j] > movie_tmp[j]) ? data_hw_tmp[i][j] - movie_tmp[j] : movie_tmp[j] - data_hw_tmp[i][j];
			sum += diff * diff;
		}
		dists_hw_tmp[i] = sqrt(sum.to_float());
	}

WRITE_DISTS:
	for (i = 0; i < MOVIES_NUM; i++) {
#pragma HLS pipeline II=1
#pragma HLS unroll factor=4
		dists_hw[i] = dists_hw_tmp[i];
	}
}
