// calcDist.cpp -- hardware kernel (top function: calcDistancesHW)
// Σχέδιο D7 (τελικό 1Γ). Όπως το D6 και unroll factor=4 στους βρόχους LOAD_DATA_HW_TMP και WRITE_DISTS.
// Ο δίαυλος AXI είναι 128 bit, δηλαδή 4 float ανά κύκλο. Με unroll 4 διαβάζουμε και γράφουμε 4 τιμές ανά κύκλο.

#include <math.h>
#include "calcDist.h"

void calcDistancesHW(float *data_hw, float *dists_hw)
{

//  the depth below fixes that so C/RTL co-simulation transfers the whole array)
#pragma HLS INTERFACE mode=m_axi port=data_hw  offset=slave bundle=gmem depth=32768 max_widen_bitwidth=128
#pragma HLS INTERFACE mode=m_axi port=dists_hw offset=slave bundle=gmem depth=1024  max_widen_bitwidth=128
#pragma HLS INTERFACE mode=s_axilite port=return

	float data_hw_tmp[MOVIES_NUM][USERS_NUM];
#pragma HLS array_partition variable=data_hw_tmp type=complete dim=2
	float movie_tmp[USERS_NUM];
#pragma HLS array_partition variable=movie_tmp type=complete
	float dists_hw_tmp[MOVIES_NUM];
#pragma HLS array_partition variable=dists_hw_tmp type=cyclic factor=4

LOAD_DATA_HW_TMP:
	for (int i = 0; i < MOVIES_NUM; i++) {
		for (int j = 0; j < USERS_NUM; j++) {
#pragma HLS pipeline II=1
#pragma HLS unroll factor=4
			data_hw_tmp[i][j] = data_hw[i * USERS_NUM + j];
		}
	}

LOAD_MOVIE_TMP:
	for (int i = 0; i < USERS_NUM; i++){
#pragma HLS pipeline II=1
		movie_tmp[i] = data_hw_tmp[MOVIE_ID][i];
	}

COMPUTE_DISTS:
	for (int i = 0; i < MOVIES_NUM; i++) {
#pragma HLS pipeline II=1
		float sum = 0.0, diff = 0.0;
		for (int j = 0; j < USERS_NUM; j++){
			diff = data_hw_tmp[i][j] - movie_tmp[j];
			sum += diff * diff;
		}
		dists_hw_tmp[i] = sqrt(sum);
	}

WRITE_DISTS:
	for (int i = 0; i < MOVIES_NUM; i++) {
#pragma HLS pipeline II=1
#pragma HLS unroll factor=4
		dists_hw[i] = dists_hw_tmp[i];
	}
}
