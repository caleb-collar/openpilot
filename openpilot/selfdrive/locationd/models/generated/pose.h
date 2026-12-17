#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_err_fun(double *nom_x, double *delta_x, double *out_6559889321615377044);
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_3866481561878613103);
void pose_H_mod_fun(double *state, double *out_3547409164984144349);
void pose_f_fun(double *state, double dt, double *out_5237042382847241678);
void pose_F_fun(double *state, double dt, double *out_8008001195612472608);
void pose_h_4(double *state, double *unused, double *out_7737431102794949017);
void pose_H_4(double *state, double *unused, double *out_4301570167038856956);
void pose_h_10(double *state, double *unused, double *out_1860349417007148512);
void pose_H_10(double *state, double *unused, double *out_1953500370452557282);
void pose_h_13(double *state, double *unused, double *out_789734173392107736);
void pose_H_13(double *state, double *unused, double *out_4866172086720701060);
void pose_h_14(double *state, double *unused, double *out_4724451211097416944);
void pose_H_14(double *state, double *unused, double *out_1218781734743484660);
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt);
}