#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void car_update_25(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_24(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_30(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_26(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_27(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_29(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_28(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_31(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_err_fun(double *nom_x, double *delta_x, double *out_5422543299131052164);
void car_inv_err_fun(double *nom_x, double *true_x, double *out_783407922629445996);
void car_H_mod_fun(double *state, double *out_3591962437850799725);
void car_f_fun(double *state, double dt, double *out_6934464710593581523);
void car_F_fun(double *state, double dt, double *out_4275196891065581730);
void car_h_25(double *state, double *unused, double *out_1082928665800480118);
void car_H_25(double *state, double *unused, double *out_4097296880051096437);
void car_h_24(double *state, double *unused, double *out_2497070824737728134);
void car_H_24(double *state, double *unused, double *out_7773875387066937078);
void car_h_30(double *state, double *unused, double *out_2137698207207910344);
void car_H_30(double *state, double *unused, double *out_7432756852166838424);
void car_h_26(double *state, double *unused, double *out_6195028100277091550);
void car_H_26(double *state, double *unused, double *out_7401822849811897038);
void car_h_27(double *state, double *unused, double *out_5140258558869661324);
void car_H_27(double *state, double *unused, double *out_8839223909742288281);
void car_h_29(double *state, double *unused, double *out_3620286706785827612);
void car_H_29(double *state, double *unused, double *out_6922525507852446240);
void car_h_28(double *state, double *unused, double *out_6083768411771323759);
void car_H_28(double *state, double *unused, double *out_6441819548787574802);
void car_h_31(double *state, double *unused, double *out_1645271145266766977);
void car_H_31(double *state, double *unused, double *out_7272771943146637926);
void car_predict(double *in_x, double *in_P, double *in_Q, double dt);
void car_set_rotational_inertia(double x);
void car_set_center_to_front(double x);
void car_set_center_to_rear(double x);
void car_set_stiffness_front(double x);
void car_set_stiffness_rear(double x);
}