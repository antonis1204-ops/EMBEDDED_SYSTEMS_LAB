// calcDist.cpp -- hardware kernel (top function: calcDistancesHW)
// Ερώτημα 4β. Ίδιο με το ερώτημα 2, αλλά τα δεδομένα έρχονται από την DDR σε 8 bit αντί για float.
// Ο host στέλνει κάθε βαθμολογία × 2 (ακέραιος 0 έως 10). Ένα beat των 128 bit φέρνει 16 βαθμολογίες αντί για 4.

#include <math.h>
#include "calcDist.h"

void calcDistancesHW(unsigned char *data_hw, float *dists_hw)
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
#pragma HLS unroll factor=16
			// Από βαθμολογία × 2 πίσω σε βαθμολογία. Το >> 1 διαιρεί με 2 χωρίς απώλεια (DEC_BITS = 2).
			data_hw_tmp[i][j] = ((DTYPE1)data_hw[i * USERS_NUM + j]) >> 1;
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
