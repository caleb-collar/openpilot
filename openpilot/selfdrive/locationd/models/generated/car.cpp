#include "car.h"

namespace {
#define DIM 9
#define EDIM 9
#define MEDIM 9
typedef void (*Hfun)(double *, double *, double *);

double rotational_inertia;

void set_rotational_inertia(double x){ rotational_inertia = x;}

double center_to_front;

void set_center_to_front(double x){ center_to_front = x;}

double center_to_rear;

void set_center_to_rear(double x){ center_to_rear = x;}

double stiffness_front;

void set_stiffness_front(double x){ stiffness_front = x;}

double stiffness_rear;

void set_stiffness_rear(double x){ stiffness_rear = x;}
const static double MAHA_THRESH_25 = 3.8414588206941227;
const static double MAHA_THRESH_24 = 5.991464547107981;
const static double MAHA_THRESH_30 = 3.8414588206941227;
const static double MAHA_THRESH_26 = 3.8414588206941227;
const static double MAHA_THRESH_27 = 3.8414588206941227;
const static double MAHA_THRESH_29 = 3.8414588206941227;
const static double MAHA_THRESH_28 = 3.8414588206941227;
const static double MAHA_THRESH_31 = 3.8414588206941227;

/******************************************************************************
 *                      Code generated with SymPy 1.14.0                      *
 *                                                                            *
 *              See http://www.sympy.org/ for more information.               *
 *                                                                            *
 *                         This file is part of 'ekf'                         *
 ******************************************************************************/
void err_fun(double *nom_x, double *delta_x, double *out_5422543299131052164) {
   out_5422543299131052164[0] = delta_x[0] + nom_x[0];
   out_5422543299131052164[1] = delta_x[1] + nom_x[1];
   out_5422543299131052164[2] = delta_x[2] + nom_x[2];
   out_5422543299131052164[3] = delta_x[3] + nom_x[3];
   out_5422543299131052164[4] = delta_x[4] + nom_x[4];
   out_5422543299131052164[5] = delta_x[5] + nom_x[5];
   out_5422543299131052164[6] = delta_x[6] + nom_x[6];
   out_5422543299131052164[7] = delta_x[7] + nom_x[7];
   out_5422543299131052164[8] = delta_x[8] + nom_x[8];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_783407922629445996) {
   out_783407922629445996[0] = -nom_x[0] + true_x[0];
   out_783407922629445996[1] = -nom_x[1] + true_x[1];
   out_783407922629445996[2] = -nom_x[2] + true_x[2];
   out_783407922629445996[3] = -nom_x[3] + true_x[3];
   out_783407922629445996[4] = -nom_x[4] + true_x[4];
   out_783407922629445996[5] = -nom_x[5] + true_x[5];
   out_783407922629445996[6] = -nom_x[6] + true_x[6];
   out_783407922629445996[7] = -nom_x[7] + true_x[7];
   out_783407922629445996[8] = -nom_x[8] + true_x[8];
}
void H_mod_fun(double *state, double *out_3591962437850799725) {
   out_3591962437850799725[0] = 1.0;
   out_3591962437850799725[1] = 0.0;
   out_3591962437850799725[2] = 0.0;
   out_3591962437850799725[3] = 0.0;
   out_3591962437850799725[4] = 0.0;
   out_3591962437850799725[5] = 0.0;
   out_3591962437850799725[6] = 0.0;
   out_3591962437850799725[7] = 0.0;
   out_3591962437850799725[8] = 0.0;
   out_3591962437850799725[9] = 0.0;
   out_3591962437850799725[10] = 1.0;
   out_3591962437850799725[11] = 0.0;
   out_3591962437850799725[12] = 0.0;
   out_3591962437850799725[13] = 0.0;
   out_3591962437850799725[14] = 0.0;
   out_3591962437850799725[15] = 0.0;
   out_3591962437850799725[16] = 0.0;
   out_3591962437850799725[17] = 0.0;
   out_3591962437850799725[18] = 0.0;
   out_3591962437850799725[19] = 0.0;
   out_3591962437850799725[20] = 1.0;
   out_3591962437850799725[21] = 0.0;
   out_3591962437850799725[22] = 0.0;
   out_3591962437850799725[23] = 0.0;
   out_3591962437850799725[24] = 0.0;
   out_3591962437850799725[25] = 0.0;
   out_3591962437850799725[26] = 0.0;
   out_3591962437850799725[27] = 0.0;
   out_3591962437850799725[28] = 0.0;
   out_3591962437850799725[29] = 0.0;
   out_3591962437850799725[30] = 1.0;
   out_3591962437850799725[31] = 0.0;
   out_3591962437850799725[32] = 0.0;
   out_3591962437850799725[33] = 0.0;
   out_3591962437850799725[34] = 0.0;
   out_3591962437850799725[35] = 0.0;
   out_3591962437850799725[36] = 0.0;
   out_3591962437850799725[37] = 0.0;
   out_3591962437850799725[38] = 0.0;
   out_3591962437850799725[39] = 0.0;
   out_3591962437850799725[40] = 1.0;
   out_3591962437850799725[41] = 0.0;
   out_3591962437850799725[42] = 0.0;
   out_3591962437850799725[43] = 0.0;
   out_3591962437850799725[44] = 0.0;
   out_3591962437850799725[45] = 0.0;
   out_3591962437850799725[46] = 0.0;
   out_3591962437850799725[47] = 0.0;
   out_3591962437850799725[48] = 0.0;
   out_3591962437850799725[49] = 0.0;
   out_3591962437850799725[50] = 1.0;
   out_3591962437850799725[51] = 0.0;
   out_3591962437850799725[52] = 0.0;
   out_3591962437850799725[53] = 0.0;
   out_3591962437850799725[54] = 0.0;
   out_3591962437850799725[55] = 0.0;
   out_3591962437850799725[56] = 0.0;
   out_3591962437850799725[57] = 0.0;
   out_3591962437850799725[58] = 0.0;
   out_3591962437850799725[59] = 0.0;
   out_3591962437850799725[60] = 1.0;
   out_3591962437850799725[61] = 0.0;
   out_3591962437850799725[62] = 0.0;
   out_3591962437850799725[63] = 0.0;
   out_3591962437850799725[64] = 0.0;
   out_3591962437850799725[65] = 0.0;
   out_3591962437850799725[66] = 0.0;
   out_3591962437850799725[67] = 0.0;
   out_3591962437850799725[68] = 0.0;
   out_3591962437850799725[69] = 0.0;
   out_3591962437850799725[70] = 1.0;
   out_3591962437850799725[71] = 0.0;
   out_3591962437850799725[72] = 0.0;
   out_3591962437850799725[73] = 0.0;
   out_3591962437850799725[74] = 0.0;
   out_3591962437850799725[75] = 0.0;
   out_3591962437850799725[76] = 0.0;
   out_3591962437850799725[77] = 0.0;
   out_3591962437850799725[78] = 0.0;
   out_3591962437850799725[79] = 0.0;
   out_3591962437850799725[80] = 1.0;
}
void f_fun(double *state, double dt, double *out_6934464710593581523) {
   out_6934464710593581523[0] = state[0];
   out_6934464710593581523[1] = state[1];
   out_6934464710593581523[2] = state[2];
   out_6934464710593581523[3] = state[3];
   out_6934464710593581523[4] = state[4];
   out_6934464710593581523[5] = dt*(stiffness_front*(-state[2] - state[3] + state[7])*state[0]/state[1] + (-stiffness_front*state[0] - stiffness_rear*state[0])*state[5]/state[4] + ((-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/state[4] - state[4])*state[6] - 9.8100000000000005*state[8]) + state[5];
   out_6934464710593581523[6] = dt*(center_to_front*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/(rotational_inertia*state[1]) + (-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])*state[5]/(rotational_inertia*state[4]) + (-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])*state[6]/(rotational_inertia*state[4])) + state[6];
   out_6934464710593581523[7] = state[7];
   out_6934464710593581523[8] = state[8];
}
void F_fun(double *state, double dt, double *out_4275196891065581730) {
   out_4275196891065581730[0] = 1;
   out_4275196891065581730[1] = 0;
   out_4275196891065581730[2] = 0;
   out_4275196891065581730[3] = 0;
   out_4275196891065581730[4] = 0;
   out_4275196891065581730[5] = 0;
   out_4275196891065581730[6] = 0;
   out_4275196891065581730[7] = 0;
   out_4275196891065581730[8] = 0;
   out_4275196891065581730[9] = 0;
   out_4275196891065581730[10] = 1;
   out_4275196891065581730[11] = 0;
   out_4275196891065581730[12] = 0;
   out_4275196891065581730[13] = 0;
   out_4275196891065581730[14] = 0;
   out_4275196891065581730[15] = 0;
   out_4275196891065581730[16] = 0;
   out_4275196891065581730[17] = 0;
   out_4275196891065581730[18] = 0;
   out_4275196891065581730[19] = 0;
   out_4275196891065581730[20] = 1;
   out_4275196891065581730[21] = 0;
   out_4275196891065581730[22] = 0;
   out_4275196891065581730[23] = 0;
   out_4275196891065581730[24] = 0;
   out_4275196891065581730[25] = 0;
   out_4275196891065581730[26] = 0;
   out_4275196891065581730[27] = 0;
   out_4275196891065581730[28] = 0;
   out_4275196891065581730[29] = 0;
   out_4275196891065581730[30] = 1;
   out_4275196891065581730[31] = 0;
   out_4275196891065581730[32] = 0;
   out_4275196891065581730[33] = 0;
   out_4275196891065581730[34] = 0;
   out_4275196891065581730[35] = 0;
   out_4275196891065581730[36] = 0;
   out_4275196891065581730[37] = 0;
   out_4275196891065581730[38] = 0;
   out_4275196891065581730[39] = 0;
   out_4275196891065581730[40] = 1;
   out_4275196891065581730[41] = 0;
   out_4275196891065581730[42] = 0;
   out_4275196891065581730[43] = 0;
   out_4275196891065581730[44] = 0;
   out_4275196891065581730[45] = dt*(stiffness_front*(-state[2] - state[3] + state[7])/state[1] + (-stiffness_front - stiffness_rear)*state[5]/state[4] + (-center_to_front*stiffness_front + center_to_rear*stiffness_rear)*state[6]/state[4]);
   out_4275196891065581730[46] = -dt*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/pow(state[1], 2);
   out_4275196891065581730[47] = -dt*stiffness_front*state[0]/state[1];
   out_4275196891065581730[48] = -dt*stiffness_front*state[0]/state[1];
   out_4275196891065581730[49] = dt*(-(-stiffness_front*state[0] - stiffness_rear*state[0])*state[5]/pow(state[4], 2) + (-(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/pow(state[4], 2) - 1)*state[6]);
   out_4275196891065581730[50] = dt*(-stiffness_front*state[0] - stiffness_rear*state[0])/state[4] + 1;
   out_4275196891065581730[51] = dt*((-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/state[4] - state[4]);
   out_4275196891065581730[52] = dt*stiffness_front*state[0]/state[1];
   out_4275196891065581730[53] = -9.8100000000000005*dt;
   out_4275196891065581730[54] = dt*(center_to_front*stiffness_front*(-state[2] - state[3] + state[7])/(rotational_inertia*state[1]) + (-center_to_front*stiffness_front + center_to_rear*stiffness_rear)*state[5]/(rotational_inertia*state[4]) + (-pow(center_to_front, 2)*stiffness_front - pow(center_to_rear, 2)*stiffness_rear)*state[6]/(rotational_inertia*state[4]));
   out_4275196891065581730[55] = -center_to_front*dt*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/(rotational_inertia*pow(state[1], 2));
   out_4275196891065581730[56] = -center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_4275196891065581730[57] = -center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_4275196891065581730[58] = dt*(-(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])*state[5]/(rotational_inertia*pow(state[4], 2)) - (-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])*state[6]/(rotational_inertia*pow(state[4], 2)));
   out_4275196891065581730[59] = dt*(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/(rotational_inertia*state[4]);
   out_4275196891065581730[60] = dt*(-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])/(rotational_inertia*state[4]) + 1;
   out_4275196891065581730[61] = center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_4275196891065581730[62] = 0;
   out_4275196891065581730[63] = 0;
   out_4275196891065581730[64] = 0;
   out_4275196891065581730[65] = 0;
   out_4275196891065581730[66] = 0;
   out_4275196891065581730[67] = 0;
   out_4275196891065581730[68] = 0;
   out_4275196891065581730[69] = 0;
   out_4275196891065581730[70] = 1;
   out_4275196891065581730[71] = 0;
   out_4275196891065581730[72] = 0;
   out_4275196891065581730[73] = 0;
   out_4275196891065581730[74] = 0;
   out_4275196891065581730[75] = 0;
   out_4275196891065581730[76] = 0;
   out_4275196891065581730[77] = 0;
   out_4275196891065581730[78] = 0;
   out_4275196891065581730[79] = 0;
   out_4275196891065581730[80] = 1;
}
void h_25(double *state, double *unused, double *out_1082928665800480118) {
   out_1082928665800480118[0] = state[6];
}
void H_25(double *state, double *unused, double *out_4097296880051096437) {
   out_4097296880051096437[0] = 0;
   out_4097296880051096437[1] = 0;
   out_4097296880051096437[2] = 0;
   out_4097296880051096437[3] = 0;
   out_4097296880051096437[4] = 0;
   out_4097296880051096437[5] = 0;
   out_4097296880051096437[6] = 1;
   out_4097296880051096437[7] = 0;
   out_4097296880051096437[8] = 0;
}
void h_24(double *state, double *unused, double *out_2497070824737728134) {
   out_2497070824737728134[0] = state[4];
   out_2497070824737728134[1] = state[5];
}
void H_24(double *state, double *unused, double *out_7773875387066937078) {
   out_7773875387066937078[0] = 0;
   out_7773875387066937078[1] = 0;
   out_7773875387066937078[2] = 0;
   out_7773875387066937078[3] = 0;
   out_7773875387066937078[4] = 1;
   out_7773875387066937078[5] = 0;
   out_7773875387066937078[6] = 0;
   out_7773875387066937078[7] = 0;
   out_7773875387066937078[8] = 0;
   out_7773875387066937078[9] = 0;
   out_7773875387066937078[10] = 0;
   out_7773875387066937078[11] = 0;
   out_7773875387066937078[12] = 0;
   out_7773875387066937078[13] = 0;
   out_7773875387066937078[14] = 1;
   out_7773875387066937078[15] = 0;
   out_7773875387066937078[16] = 0;
   out_7773875387066937078[17] = 0;
}
void h_30(double *state, double *unused, double *out_2137698207207910344) {
   out_2137698207207910344[0] = state[4];
}
void H_30(double *state, double *unused, double *out_7432756852166838424) {
   out_7432756852166838424[0] = 0;
   out_7432756852166838424[1] = 0;
   out_7432756852166838424[2] = 0;
   out_7432756852166838424[3] = 0;
   out_7432756852166838424[4] = 1;
   out_7432756852166838424[5] = 0;
   out_7432756852166838424[6] = 0;
   out_7432756852166838424[7] = 0;
   out_7432756852166838424[8] = 0;
}
void h_26(double *state, double *unused, double *out_6195028100277091550) {
   out_6195028100277091550[0] = state[7];
}
void H_26(double *state, double *unused, double *out_7401822849811897038) {
   out_7401822849811897038[0] = 0;
   out_7401822849811897038[1] = 0;
   out_7401822849811897038[2] = 0;
   out_7401822849811897038[3] = 0;
   out_7401822849811897038[4] = 0;
   out_7401822849811897038[5] = 0;
   out_7401822849811897038[6] = 0;
   out_7401822849811897038[7] = 1;
   out_7401822849811897038[8] = 0;
}
void h_27(double *state, double *unused, double *out_5140258558869661324) {
   out_5140258558869661324[0] = state[3];
}
void H_27(double *state, double *unused, double *out_8839223909742288281) {
   out_8839223909742288281[0] = 0;
   out_8839223909742288281[1] = 0;
   out_8839223909742288281[2] = 0;
   out_8839223909742288281[3] = 1;
   out_8839223909742288281[4] = 0;
   out_8839223909742288281[5] = 0;
   out_8839223909742288281[6] = 0;
   out_8839223909742288281[7] = 0;
   out_8839223909742288281[8] = 0;
}
void h_29(double *state, double *unused, double *out_3620286706785827612) {
   out_3620286706785827612[0] = state[1];
}
void H_29(double *state, double *unused, double *out_6922525507852446240) {
   out_6922525507852446240[0] = 0;
   out_6922525507852446240[1] = 1;
   out_6922525507852446240[2] = 0;
   out_6922525507852446240[3] = 0;
   out_6922525507852446240[4] = 0;
   out_6922525507852446240[5] = 0;
   out_6922525507852446240[6] = 0;
   out_6922525507852446240[7] = 0;
   out_6922525507852446240[8] = 0;
}
void h_28(double *state, double *unused, double *out_6083768411771323759) {
   out_6083768411771323759[0] = state[0];
}
void H_28(double *state, double *unused, double *out_6441819548787574802) {
   out_6441819548787574802[0] = 1;
   out_6441819548787574802[1] = 0;
   out_6441819548787574802[2] = 0;
   out_6441819548787574802[3] = 0;
   out_6441819548787574802[4] = 0;
   out_6441819548787574802[5] = 0;
   out_6441819548787574802[6] = 0;
   out_6441819548787574802[7] = 0;
   out_6441819548787574802[8] = 0;
}
void h_31(double *state, double *unused, double *out_1645271145266766977) {
   out_1645271145266766977[0] = state[8];
}
void H_31(double *state, double *unused, double *out_7272771943146637926) {
   out_7272771943146637926[0] = 0;
   out_7272771943146637926[1] = 0;
   out_7272771943146637926[2] = 0;
   out_7272771943146637926[3] = 0;
   out_7272771943146637926[4] = 0;
   out_7272771943146637926[5] = 0;
   out_7272771943146637926[6] = 0;
   out_7272771943146637926[7] = 0;
   out_7272771943146637926[8] = 1;
}
#include <eigen3/Eigen/Dense>
#include <iostream>

typedef Eigen::Matrix<double, DIM, DIM, Eigen::RowMajor> DDM;
typedef Eigen::Matrix<double, EDIM, EDIM, Eigen::RowMajor> EEM;
typedef Eigen::Matrix<double, DIM, EDIM, Eigen::RowMajor> DEM;

void predict(double *in_x, double *in_P, double *in_Q, double dt) {
  typedef Eigen::Matrix<double, MEDIM, MEDIM, Eigen::RowMajor> RRM;

  double nx[DIM] = {0};
  double in_F[EDIM*EDIM] = {0};

  // functions from sympy
  f_fun(in_x, dt, nx);
  F_fun(in_x, dt, in_F);


  EEM F(in_F);
  EEM P(in_P);
  EEM Q(in_Q);

  RRM F_main = F.topLeftCorner(MEDIM, MEDIM);
  P.topLeftCorner(MEDIM, MEDIM) = (F_main * P.topLeftCorner(MEDIM, MEDIM)) * F_main.transpose();
  P.topRightCorner(MEDIM, EDIM - MEDIM) = F_main * P.topRightCorner(MEDIM, EDIM - MEDIM);
  P.bottomLeftCorner(EDIM - MEDIM, MEDIM) = P.bottomLeftCorner(EDIM - MEDIM, MEDIM) * F_main.transpose();

  P = P + dt*Q;

  // copy out state
  memcpy(in_x, nx, DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
}

// note: extra_args dim only correct when null space projecting
// otherwise 1
template <int ZDIM, int EADIM, bool MAHA_TEST>
void update(double *in_x, double *in_P, Hfun h_fun, Hfun H_fun, Hfun Hea_fun, double *in_z, double *in_R, double *in_ea, double MAHA_THRESHOLD) {
  typedef Eigen::Matrix<double, ZDIM, ZDIM, Eigen::RowMajor> ZZM;
  typedef Eigen::Matrix<double, ZDIM, DIM, Eigen::RowMajor> ZDM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, EDIM, Eigen::RowMajor> XEM;
  //typedef Eigen::Matrix<double, EDIM, ZDIM, Eigen::RowMajor> EZM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, 1> X1M;
  typedef Eigen::Matrix<double, Eigen::Dynamic, Eigen::Dynamic, Eigen::RowMajor> XXM;

  double in_hx[ZDIM] = {0};
  double in_H[ZDIM * DIM] = {0};
  double in_H_mod[EDIM * DIM] = {0};
  double delta_x[EDIM] = {0};
  double x_new[DIM] = {0};


  // state x, P
  Eigen::Matrix<double, ZDIM, 1> z(in_z);
  EEM P(in_P);
  ZZM pre_R(in_R);

  // functions from sympy
  h_fun(in_x, in_ea, in_hx);
  H_fun(in_x, in_ea, in_H);
  ZDM pre_H(in_H);

  // get y (y = z - hx)
  Eigen::Matrix<double, ZDIM, 1> pre_y(in_hx); pre_y = z - pre_y;
  X1M y; XXM H; XXM R;
  if (Hea_fun){
    typedef Eigen::Matrix<double, ZDIM, EADIM, Eigen::RowMajor> ZAM;
    double in_Hea[ZDIM * EADIM] = {0};
    Hea_fun(in_x, in_ea, in_Hea);
    ZAM Hea(in_Hea);
    XXM A = Hea.transpose().fullPivLu().kernel();


    y = A.transpose() * pre_y;
    H = A.transpose() * pre_H;
    R = A.transpose() * pre_R * A;
  } else {
    y = pre_y;
    H = pre_H;
    R = pre_R;
  }
  // get modified H
  H_mod_fun(in_x, in_H_mod);
  DEM H_mod(in_H_mod);
  XEM H_err = H * H_mod;

  // Do mahalobis distance test
  if (MAHA_TEST){
    XXM a = (H_err * P * H_err.transpose() + R).inverse();
    double maha_dist = y.transpose() * a * y;
    if (maha_dist > MAHA_THRESHOLD){
      R = 1.0e16 * R;
    }
  }

  // Outlier resilient weighting
  double weight = 1;//(1.5)/(1 + y.squaredNorm()/R.sum());

  // kalman gains and I_KH
  XXM S = ((H_err * P) * H_err.transpose()) + R/weight;
  XEM KT = S.fullPivLu().solve(H_err * P.transpose());
  //EZM K = KT.transpose(); TODO: WHY DOES THIS NOT COMPILE?
  //EZM K = S.fullPivLu().solve(H_err * P.transpose()).transpose();
  //std::cout << "Here is the matrix rot:\n" << K << std::endl;
  EEM I_KH = Eigen::Matrix<double, EDIM, EDIM>::Identity() - (KT.transpose() * H_err);

  // update state by injecting dx
  Eigen::Matrix<double, EDIM, 1> dx(delta_x);
  dx  = (KT.transpose() * y);
  memcpy(delta_x, dx.data(), EDIM * sizeof(double));
  err_fun(in_x, delta_x, x_new);
  Eigen::Matrix<double, DIM, 1> x(x_new);

  // update cov
  P = ((I_KH * P) * I_KH.transpose()) + ((KT.transpose() * R) * KT);

  // copy out state
  memcpy(in_x, x.data(), DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
  memcpy(in_z, y.data(), y.rows() * sizeof(double));
}




}
extern "C" {

void car_update_25(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_25, H_25, NULL, in_z, in_R, in_ea, MAHA_THRESH_25);
}
void car_update_24(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<2, 3, 0>(in_x, in_P, h_24, H_24, NULL, in_z, in_R, in_ea, MAHA_THRESH_24);
}
void car_update_30(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_30, H_30, NULL, in_z, in_R, in_ea, MAHA_THRESH_30);
}
void car_update_26(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_26, H_26, NULL, in_z, in_R, in_ea, MAHA_THRESH_26);
}
void car_update_27(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_27, H_27, NULL, in_z, in_R, in_ea, MAHA_THRESH_27);
}
void car_update_29(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_29, H_29, NULL, in_z, in_R, in_ea, MAHA_THRESH_29);
}
void car_update_28(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_28, H_28, NULL, in_z, in_R, in_ea, MAHA_THRESH_28);
}
void car_update_31(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_31, H_31, NULL, in_z, in_R, in_ea, MAHA_THRESH_31);
}
void car_err_fun(double *nom_x, double *delta_x, double *out_5422543299131052164) {
  err_fun(nom_x, delta_x, out_5422543299131052164);
}
void car_inv_err_fun(double *nom_x, double *true_x, double *out_783407922629445996) {
  inv_err_fun(nom_x, true_x, out_783407922629445996);
}
void car_H_mod_fun(double *state, double *out_3591962437850799725) {
  H_mod_fun(state, out_3591962437850799725);
}
void car_f_fun(double *state, double dt, double *out_6934464710593581523) {
  f_fun(state,  dt, out_6934464710593581523);
}
void car_F_fun(double *state, double dt, double *out_4275196891065581730) {
  F_fun(state,  dt, out_4275196891065581730);
}
void car_h_25(double *state, double *unused, double *out_1082928665800480118) {
  h_25(state, unused, out_1082928665800480118);
}
void car_H_25(double *state, double *unused, double *out_4097296880051096437) {
  H_25(state, unused, out_4097296880051096437);
}
void car_h_24(double *state, double *unused, double *out_2497070824737728134) {
  h_24(state, unused, out_2497070824737728134);
}
void car_H_24(double *state, double *unused, double *out_7773875387066937078) {
  H_24(state, unused, out_7773875387066937078);
}
void car_h_30(double *state, double *unused, double *out_2137698207207910344) {
  h_30(state, unused, out_2137698207207910344);
}
void car_H_30(double *state, double *unused, double *out_7432756852166838424) {
  H_30(state, unused, out_7432756852166838424);
}
void car_h_26(double *state, double *unused, double *out_6195028100277091550) {
  h_26(state, unused, out_6195028100277091550);
}
void car_H_26(double *state, double *unused, double *out_7401822849811897038) {
  H_26(state, unused, out_7401822849811897038);
}
void car_h_27(double *state, double *unused, double *out_5140258558869661324) {
  h_27(state, unused, out_5140258558869661324);
}
void car_H_27(double *state, double *unused, double *out_8839223909742288281) {
  H_27(state, unused, out_8839223909742288281);
}
void car_h_29(double *state, double *unused, double *out_3620286706785827612) {
  h_29(state, unused, out_3620286706785827612);
}
void car_H_29(double *state, double *unused, double *out_6922525507852446240) {
  H_29(state, unused, out_6922525507852446240);
}
void car_h_28(double *state, double *unused, double *out_6083768411771323759) {
  h_28(state, unused, out_6083768411771323759);
}
void car_H_28(double *state, double *unused, double *out_6441819548787574802) {
  H_28(state, unused, out_6441819548787574802);
}
void car_h_31(double *state, double *unused, double *out_1645271145266766977) {
  h_31(state, unused, out_1645271145266766977);
}
void car_H_31(double *state, double *unused, double *out_7272771943146637926) {
  H_31(state, unused, out_7272771943146637926);
}
void car_predict(double *in_x, double *in_P, double *in_Q, double dt) {
  predict(in_x, in_P, in_Q, dt);
}
void car_set_rotational_inertia(double x) {
  set_rotational_inertia(x);
}
void car_set_center_to_front(double x) {
  set_center_to_front(x);
}
void car_set_center_to_rear(double x) {
  set_center_to_rear(x);
}
void car_set_stiffness_front(double x) {
  set_stiffness_front(x);
}
void car_set_stiffness_rear(double x) {
  set_stiffness_rear(x);
}
}

const EKF car = {
  .name = "car",
  .kinds = { 25, 24, 30, 26, 27, 29, 28, 31 },
  .feature_kinds = {  },
  .f_fun = car_f_fun,
  .F_fun = car_F_fun,
  .err_fun = car_err_fun,
  .inv_err_fun = car_inv_err_fun,
  .H_mod_fun = car_H_mod_fun,
  .predict = car_predict,
  .hs = {
    { 25, car_h_25 },
    { 24, car_h_24 },
    { 30, car_h_30 },
    { 26, car_h_26 },
    { 27, car_h_27 },
    { 29, car_h_29 },
    { 28, car_h_28 },
    { 31, car_h_31 },
  },
  .Hs = {
    { 25, car_H_25 },
    { 24, car_H_24 },
    { 30, car_H_30 },
    { 26, car_H_26 },
    { 27, car_H_27 },
    { 29, car_H_29 },
    { 28, car_H_28 },
    { 31, car_H_31 },
  },
  .updates = {
    { 25, car_update_25 },
    { 24, car_update_24 },
    { 30, car_update_30 },
    { 26, car_update_26 },
    { 27, car_update_27 },
    { 29, car_update_29 },
    { 28, car_update_28 },
    { 31, car_update_31 },
  },
  .Hes = {
  },
  .sets = {
    { "rotational_inertia", car_set_rotational_inertia },
    { "center_to_front", car_set_center_to_front },
    { "center_to_rear", car_set_center_to_rear },
    { "stiffness_front", car_set_stiffness_front },
    { "stiffness_rear", car_set_stiffness_rear },
  },
  .extra_routines = {
  },
};

ekf_lib_init(car)
