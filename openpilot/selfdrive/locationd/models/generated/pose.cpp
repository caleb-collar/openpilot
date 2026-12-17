#include "pose.h"

namespace {
#define DIM 18
#define EDIM 18
#define MEDIM 18
typedef void (*Hfun)(double *, double *, double *);
const static double MAHA_THRESH_4 = 7.814727903251177;
const static double MAHA_THRESH_10 = 7.814727903251177;
const static double MAHA_THRESH_13 = 7.814727903251177;
const static double MAHA_THRESH_14 = 7.814727903251177;

/******************************************************************************
 *                      Code generated with SymPy 1.14.0                      *
 *                                                                            *
 *              See http://www.sympy.org/ for more information.               *
 *                                                                            *
 *                         This file is part of 'ekf'                         *
 ******************************************************************************/
void err_fun(double *nom_x, double *delta_x, double *out_6559889321615377044) {
   out_6559889321615377044[0] = delta_x[0] + nom_x[0];
   out_6559889321615377044[1] = delta_x[1] + nom_x[1];
   out_6559889321615377044[2] = delta_x[2] + nom_x[2];
   out_6559889321615377044[3] = delta_x[3] + nom_x[3];
   out_6559889321615377044[4] = delta_x[4] + nom_x[4];
   out_6559889321615377044[5] = delta_x[5] + nom_x[5];
   out_6559889321615377044[6] = delta_x[6] + nom_x[6];
   out_6559889321615377044[7] = delta_x[7] + nom_x[7];
   out_6559889321615377044[8] = delta_x[8] + nom_x[8];
   out_6559889321615377044[9] = delta_x[9] + nom_x[9];
   out_6559889321615377044[10] = delta_x[10] + nom_x[10];
   out_6559889321615377044[11] = delta_x[11] + nom_x[11];
   out_6559889321615377044[12] = delta_x[12] + nom_x[12];
   out_6559889321615377044[13] = delta_x[13] + nom_x[13];
   out_6559889321615377044[14] = delta_x[14] + nom_x[14];
   out_6559889321615377044[15] = delta_x[15] + nom_x[15];
   out_6559889321615377044[16] = delta_x[16] + nom_x[16];
   out_6559889321615377044[17] = delta_x[17] + nom_x[17];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_3866481561878613103) {
   out_3866481561878613103[0] = -nom_x[0] + true_x[0];
   out_3866481561878613103[1] = -nom_x[1] + true_x[1];
   out_3866481561878613103[2] = -nom_x[2] + true_x[2];
   out_3866481561878613103[3] = -nom_x[3] + true_x[3];
   out_3866481561878613103[4] = -nom_x[4] + true_x[4];
   out_3866481561878613103[5] = -nom_x[5] + true_x[5];
   out_3866481561878613103[6] = -nom_x[6] + true_x[6];
   out_3866481561878613103[7] = -nom_x[7] + true_x[7];
   out_3866481561878613103[8] = -nom_x[8] + true_x[8];
   out_3866481561878613103[9] = -nom_x[9] + true_x[9];
   out_3866481561878613103[10] = -nom_x[10] + true_x[10];
   out_3866481561878613103[11] = -nom_x[11] + true_x[11];
   out_3866481561878613103[12] = -nom_x[12] + true_x[12];
   out_3866481561878613103[13] = -nom_x[13] + true_x[13];
   out_3866481561878613103[14] = -nom_x[14] + true_x[14];
   out_3866481561878613103[15] = -nom_x[15] + true_x[15];
   out_3866481561878613103[16] = -nom_x[16] + true_x[16];
   out_3866481561878613103[17] = -nom_x[17] + true_x[17];
}
void H_mod_fun(double *state, double *out_3547409164984144349) {
   out_3547409164984144349[0] = 1.0;
   out_3547409164984144349[1] = 0.0;
   out_3547409164984144349[2] = 0.0;
   out_3547409164984144349[3] = 0.0;
   out_3547409164984144349[4] = 0.0;
   out_3547409164984144349[5] = 0.0;
   out_3547409164984144349[6] = 0.0;
   out_3547409164984144349[7] = 0.0;
   out_3547409164984144349[8] = 0.0;
   out_3547409164984144349[9] = 0.0;
   out_3547409164984144349[10] = 0.0;
   out_3547409164984144349[11] = 0.0;
   out_3547409164984144349[12] = 0.0;
   out_3547409164984144349[13] = 0.0;
   out_3547409164984144349[14] = 0.0;
   out_3547409164984144349[15] = 0.0;
   out_3547409164984144349[16] = 0.0;
   out_3547409164984144349[17] = 0.0;
   out_3547409164984144349[18] = 0.0;
   out_3547409164984144349[19] = 1.0;
   out_3547409164984144349[20] = 0.0;
   out_3547409164984144349[21] = 0.0;
   out_3547409164984144349[22] = 0.0;
   out_3547409164984144349[23] = 0.0;
   out_3547409164984144349[24] = 0.0;
   out_3547409164984144349[25] = 0.0;
   out_3547409164984144349[26] = 0.0;
   out_3547409164984144349[27] = 0.0;
   out_3547409164984144349[28] = 0.0;
   out_3547409164984144349[29] = 0.0;
   out_3547409164984144349[30] = 0.0;
   out_3547409164984144349[31] = 0.0;
   out_3547409164984144349[32] = 0.0;
   out_3547409164984144349[33] = 0.0;
   out_3547409164984144349[34] = 0.0;
   out_3547409164984144349[35] = 0.0;
   out_3547409164984144349[36] = 0.0;
   out_3547409164984144349[37] = 0.0;
   out_3547409164984144349[38] = 1.0;
   out_3547409164984144349[39] = 0.0;
   out_3547409164984144349[40] = 0.0;
   out_3547409164984144349[41] = 0.0;
   out_3547409164984144349[42] = 0.0;
   out_3547409164984144349[43] = 0.0;
   out_3547409164984144349[44] = 0.0;
   out_3547409164984144349[45] = 0.0;
   out_3547409164984144349[46] = 0.0;
   out_3547409164984144349[47] = 0.0;
   out_3547409164984144349[48] = 0.0;
   out_3547409164984144349[49] = 0.0;
   out_3547409164984144349[50] = 0.0;
   out_3547409164984144349[51] = 0.0;
   out_3547409164984144349[52] = 0.0;
   out_3547409164984144349[53] = 0.0;
   out_3547409164984144349[54] = 0.0;
   out_3547409164984144349[55] = 0.0;
   out_3547409164984144349[56] = 0.0;
   out_3547409164984144349[57] = 1.0;
   out_3547409164984144349[58] = 0.0;
   out_3547409164984144349[59] = 0.0;
   out_3547409164984144349[60] = 0.0;
   out_3547409164984144349[61] = 0.0;
   out_3547409164984144349[62] = 0.0;
   out_3547409164984144349[63] = 0.0;
   out_3547409164984144349[64] = 0.0;
   out_3547409164984144349[65] = 0.0;
   out_3547409164984144349[66] = 0.0;
   out_3547409164984144349[67] = 0.0;
   out_3547409164984144349[68] = 0.0;
   out_3547409164984144349[69] = 0.0;
   out_3547409164984144349[70] = 0.0;
   out_3547409164984144349[71] = 0.0;
   out_3547409164984144349[72] = 0.0;
   out_3547409164984144349[73] = 0.0;
   out_3547409164984144349[74] = 0.0;
   out_3547409164984144349[75] = 0.0;
   out_3547409164984144349[76] = 1.0;
   out_3547409164984144349[77] = 0.0;
   out_3547409164984144349[78] = 0.0;
   out_3547409164984144349[79] = 0.0;
   out_3547409164984144349[80] = 0.0;
   out_3547409164984144349[81] = 0.0;
   out_3547409164984144349[82] = 0.0;
   out_3547409164984144349[83] = 0.0;
   out_3547409164984144349[84] = 0.0;
   out_3547409164984144349[85] = 0.0;
   out_3547409164984144349[86] = 0.0;
   out_3547409164984144349[87] = 0.0;
   out_3547409164984144349[88] = 0.0;
   out_3547409164984144349[89] = 0.0;
   out_3547409164984144349[90] = 0.0;
   out_3547409164984144349[91] = 0.0;
   out_3547409164984144349[92] = 0.0;
   out_3547409164984144349[93] = 0.0;
   out_3547409164984144349[94] = 0.0;
   out_3547409164984144349[95] = 1.0;
   out_3547409164984144349[96] = 0.0;
   out_3547409164984144349[97] = 0.0;
   out_3547409164984144349[98] = 0.0;
   out_3547409164984144349[99] = 0.0;
   out_3547409164984144349[100] = 0.0;
   out_3547409164984144349[101] = 0.0;
   out_3547409164984144349[102] = 0.0;
   out_3547409164984144349[103] = 0.0;
   out_3547409164984144349[104] = 0.0;
   out_3547409164984144349[105] = 0.0;
   out_3547409164984144349[106] = 0.0;
   out_3547409164984144349[107] = 0.0;
   out_3547409164984144349[108] = 0.0;
   out_3547409164984144349[109] = 0.0;
   out_3547409164984144349[110] = 0.0;
   out_3547409164984144349[111] = 0.0;
   out_3547409164984144349[112] = 0.0;
   out_3547409164984144349[113] = 0.0;
   out_3547409164984144349[114] = 1.0;
   out_3547409164984144349[115] = 0.0;
   out_3547409164984144349[116] = 0.0;
   out_3547409164984144349[117] = 0.0;
   out_3547409164984144349[118] = 0.0;
   out_3547409164984144349[119] = 0.0;
   out_3547409164984144349[120] = 0.0;
   out_3547409164984144349[121] = 0.0;
   out_3547409164984144349[122] = 0.0;
   out_3547409164984144349[123] = 0.0;
   out_3547409164984144349[124] = 0.0;
   out_3547409164984144349[125] = 0.0;
   out_3547409164984144349[126] = 0.0;
   out_3547409164984144349[127] = 0.0;
   out_3547409164984144349[128] = 0.0;
   out_3547409164984144349[129] = 0.0;
   out_3547409164984144349[130] = 0.0;
   out_3547409164984144349[131] = 0.0;
   out_3547409164984144349[132] = 0.0;
   out_3547409164984144349[133] = 1.0;
   out_3547409164984144349[134] = 0.0;
   out_3547409164984144349[135] = 0.0;
   out_3547409164984144349[136] = 0.0;
   out_3547409164984144349[137] = 0.0;
   out_3547409164984144349[138] = 0.0;
   out_3547409164984144349[139] = 0.0;
   out_3547409164984144349[140] = 0.0;
   out_3547409164984144349[141] = 0.0;
   out_3547409164984144349[142] = 0.0;
   out_3547409164984144349[143] = 0.0;
   out_3547409164984144349[144] = 0.0;
   out_3547409164984144349[145] = 0.0;
   out_3547409164984144349[146] = 0.0;
   out_3547409164984144349[147] = 0.0;
   out_3547409164984144349[148] = 0.0;
   out_3547409164984144349[149] = 0.0;
   out_3547409164984144349[150] = 0.0;
   out_3547409164984144349[151] = 0.0;
   out_3547409164984144349[152] = 1.0;
   out_3547409164984144349[153] = 0.0;
   out_3547409164984144349[154] = 0.0;
   out_3547409164984144349[155] = 0.0;
   out_3547409164984144349[156] = 0.0;
   out_3547409164984144349[157] = 0.0;
   out_3547409164984144349[158] = 0.0;
   out_3547409164984144349[159] = 0.0;
   out_3547409164984144349[160] = 0.0;
   out_3547409164984144349[161] = 0.0;
   out_3547409164984144349[162] = 0.0;
   out_3547409164984144349[163] = 0.0;
   out_3547409164984144349[164] = 0.0;
   out_3547409164984144349[165] = 0.0;
   out_3547409164984144349[166] = 0.0;
   out_3547409164984144349[167] = 0.0;
   out_3547409164984144349[168] = 0.0;
   out_3547409164984144349[169] = 0.0;
   out_3547409164984144349[170] = 0.0;
   out_3547409164984144349[171] = 1.0;
   out_3547409164984144349[172] = 0.0;
   out_3547409164984144349[173] = 0.0;
   out_3547409164984144349[174] = 0.0;
   out_3547409164984144349[175] = 0.0;
   out_3547409164984144349[176] = 0.0;
   out_3547409164984144349[177] = 0.0;
   out_3547409164984144349[178] = 0.0;
   out_3547409164984144349[179] = 0.0;
   out_3547409164984144349[180] = 0.0;
   out_3547409164984144349[181] = 0.0;
   out_3547409164984144349[182] = 0.0;
   out_3547409164984144349[183] = 0.0;
   out_3547409164984144349[184] = 0.0;
   out_3547409164984144349[185] = 0.0;
   out_3547409164984144349[186] = 0.0;
   out_3547409164984144349[187] = 0.0;
   out_3547409164984144349[188] = 0.0;
   out_3547409164984144349[189] = 0.0;
   out_3547409164984144349[190] = 1.0;
   out_3547409164984144349[191] = 0.0;
   out_3547409164984144349[192] = 0.0;
   out_3547409164984144349[193] = 0.0;
   out_3547409164984144349[194] = 0.0;
   out_3547409164984144349[195] = 0.0;
   out_3547409164984144349[196] = 0.0;
   out_3547409164984144349[197] = 0.0;
   out_3547409164984144349[198] = 0.0;
   out_3547409164984144349[199] = 0.0;
   out_3547409164984144349[200] = 0.0;
   out_3547409164984144349[201] = 0.0;
   out_3547409164984144349[202] = 0.0;
   out_3547409164984144349[203] = 0.0;
   out_3547409164984144349[204] = 0.0;
   out_3547409164984144349[205] = 0.0;
   out_3547409164984144349[206] = 0.0;
   out_3547409164984144349[207] = 0.0;
   out_3547409164984144349[208] = 0.0;
   out_3547409164984144349[209] = 1.0;
   out_3547409164984144349[210] = 0.0;
   out_3547409164984144349[211] = 0.0;
   out_3547409164984144349[212] = 0.0;
   out_3547409164984144349[213] = 0.0;
   out_3547409164984144349[214] = 0.0;
   out_3547409164984144349[215] = 0.0;
   out_3547409164984144349[216] = 0.0;
   out_3547409164984144349[217] = 0.0;
   out_3547409164984144349[218] = 0.0;
   out_3547409164984144349[219] = 0.0;
   out_3547409164984144349[220] = 0.0;
   out_3547409164984144349[221] = 0.0;
   out_3547409164984144349[222] = 0.0;
   out_3547409164984144349[223] = 0.0;
   out_3547409164984144349[224] = 0.0;
   out_3547409164984144349[225] = 0.0;
   out_3547409164984144349[226] = 0.0;
   out_3547409164984144349[227] = 0.0;
   out_3547409164984144349[228] = 1.0;
   out_3547409164984144349[229] = 0.0;
   out_3547409164984144349[230] = 0.0;
   out_3547409164984144349[231] = 0.0;
   out_3547409164984144349[232] = 0.0;
   out_3547409164984144349[233] = 0.0;
   out_3547409164984144349[234] = 0.0;
   out_3547409164984144349[235] = 0.0;
   out_3547409164984144349[236] = 0.0;
   out_3547409164984144349[237] = 0.0;
   out_3547409164984144349[238] = 0.0;
   out_3547409164984144349[239] = 0.0;
   out_3547409164984144349[240] = 0.0;
   out_3547409164984144349[241] = 0.0;
   out_3547409164984144349[242] = 0.0;
   out_3547409164984144349[243] = 0.0;
   out_3547409164984144349[244] = 0.0;
   out_3547409164984144349[245] = 0.0;
   out_3547409164984144349[246] = 0.0;
   out_3547409164984144349[247] = 1.0;
   out_3547409164984144349[248] = 0.0;
   out_3547409164984144349[249] = 0.0;
   out_3547409164984144349[250] = 0.0;
   out_3547409164984144349[251] = 0.0;
   out_3547409164984144349[252] = 0.0;
   out_3547409164984144349[253] = 0.0;
   out_3547409164984144349[254] = 0.0;
   out_3547409164984144349[255] = 0.0;
   out_3547409164984144349[256] = 0.0;
   out_3547409164984144349[257] = 0.0;
   out_3547409164984144349[258] = 0.0;
   out_3547409164984144349[259] = 0.0;
   out_3547409164984144349[260] = 0.0;
   out_3547409164984144349[261] = 0.0;
   out_3547409164984144349[262] = 0.0;
   out_3547409164984144349[263] = 0.0;
   out_3547409164984144349[264] = 0.0;
   out_3547409164984144349[265] = 0.0;
   out_3547409164984144349[266] = 1.0;
   out_3547409164984144349[267] = 0.0;
   out_3547409164984144349[268] = 0.0;
   out_3547409164984144349[269] = 0.0;
   out_3547409164984144349[270] = 0.0;
   out_3547409164984144349[271] = 0.0;
   out_3547409164984144349[272] = 0.0;
   out_3547409164984144349[273] = 0.0;
   out_3547409164984144349[274] = 0.0;
   out_3547409164984144349[275] = 0.0;
   out_3547409164984144349[276] = 0.0;
   out_3547409164984144349[277] = 0.0;
   out_3547409164984144349[278] = 0.0;
   out_3547409164984144349[279] = 0.0;
   out_3547409164984144349[280] = 0.0;
   out_3547409164984144349[281] = 0.0;
   out_3547409164984144349[282] = 0.0;
   out_3547409164984144349[283] = 0.0;
   out_3547409164984144349[284] = 0.0;
   out_3547409164984144349[285] = 1.0;
   out_3547409164984144349[286] = 0.0;
   out_3547409164984144349[287] = 0.0;
   out_3547409164984144349[288] = 0.0;
   out_3547409164984144349[289] = 0.0;
   out_3547409164984144349[290] = 0.0;
   out_3547409164984144349[291] = 0.0;
   out_3547409164984144349[292] = 0.0;
   out_3547409164984144349[293] = 0.0;
   out_3547409164984144349[294] = 0.0;
   out_3547409164984144349[295] = 0.0;
   out_3547409164984144349[296] = 0.0;
   out_3547409164984144349[297] = 0.0;
   out_3547409164984144349[298] = 0.0;
   out_3547409164984144349[299] = 0.0;
   out_3547409164984144349[300] = 0.0;
   out_3547409164984144349[301] = 0.0;
   out_3547409164984144349[302] = 0.0;
   out_3547409164984144349[303] = 0.0;
   out_3547409164984144349[304] = 1.0;
   out_3547409164984144349[305] = 0.0;
   out_3547409164984144349[306] = 0.0;
   out_3547409164984144349[307] = 0.0;
   out_3547409164984144349[308] = 0.0;
   out_3547409164984144349[309] = 0.0;
   out_3547409164984144349[310] = 0.0;
   out_3547409164984144349[311] = 0.0;
   out_3547409164984144349[312] = 0.0;
   out_3547409164984144349[313] = 0.0;
   out_3547409164984144349[314] = 0.0;
   out_3547409164984144349[315] = 0.0;
   out_3547409164984144349[316] = 0.0;
   out_3547409164984144349[317] = 0.0;
   out_3547409164984144349[318] = 0.0;
   out_3547409164984144349[319] = 0.0;
   out_3547409164984144349[320] = 0.0;
   out_3547409164984144349[321] = 0.0;
   out_3547409164984144349[322] = 0.0;
   out_3547409164984144349[323] = 1.0;
}
void f_fun(double *state, double dt, double *out_5237042382847241678) {
   out_5237042382847241678[0] = atan2((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), -(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]));
   out_5237042382847241678[1] = asin(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]));
   out_5237042382847241678[2] = atan2(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), -(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]));
   out_5237042382847241678[3] = dt*state[12] + state[3];
   out_5237042382847241678[4] = dt*state[13] + state[4];
   out_5237042382847241678[5] = dt*state[14] + state[5];
   out_5237042382847241678[6] = state[6];
   out_5237042382847241678[7] = state[7];
   out_5237042382847241678[8] = state[8];
   out_5237042382847241678[9] = state[9];
   out_5237042382847241678[10] = state[10];
   out_5237042382847241678[11] = state[11];
   out_5237042382847241678[12] = state[12];
   out_5237042382847241678[13] = state[13];
   out_5237042382847241678[14] = state[14];
   out_5237042382847241678[15] = state[15];
   out_5237042382847241678[16] = state[16];
   out_5237042382847241678[17] = state[17];
}
void F_fun(double *state, double dt, double *out_8008001195612472608) {
   out_8008001195612472608[0] = ((-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*cos(state[0])*cos(state[1]) - sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*cos(state[0])*cos(state[1]) - sin(dt*state[6])*sin(state[0])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8008001195612472608[1] = ((-sin(dt*state[6])*sin(dt*state[8]) - sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*cos(state[1]) - (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*sin(state[1]) - sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(state[0]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*sin(state[1]) + (-sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) + sin(dt*state[8])*cos(dt*state[6]))*cos(state[1]) - sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(state[0]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8008001195612472608[2] = 0;
   out_8008001195612472608[3] = 0;
   out_8008001195612472608[4] = 0;
   out_8008001195612472608[5] = 0;
   out_8008001195612472608[6] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(dt*cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) - dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8008001195612472608[7] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*sin(dt*state[7])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[6])*sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) - dt*sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[7])*cos(dt*state[6])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[8])*sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]) - dt*sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8008001195612472608[8] = ((dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((dt*sin(dt*state[6])*sin(dt*state[8]) + dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8008001195612472608[9] = 0;
   out_8008001195612472608[10] = 0;
   out_8008001195612472608[11] = 0;
   out_8008001195612472608[12] = 0;
   out_8008001195612472608[13] = 0;
   out_8008001195612472608[14] = 0;
   out_8008001195612472608[15] = 0;
   out_8008001195612472608[16] = 0;
   out_8008001195612472608[17] = 0;
   out_8008001195612472608[18] = (-sin(dt*state[7])*sin(state[0])*cos(state[1]) - sin(dt*state[8])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_8008001195612472608[19] = (-sin(dt*state[7])*sin(state[1])*cos(state[0]) + sin(dt*state[8])*sin(state[0])*sin(state[1])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_8008001195612472608[20] = 0;
   out_8008001195612472608[21] = 0;
   out_8008001195612472608[22] = 0;
   out_8008001195612472608[23] = 0;
   out_8008001195612472608[24] = 0;
   out_8008001195612472608[25] = (dt*sin(dt*state[7])*sin(dt*state[8])*sin(state[0])*cos(state[1]) - dt*sin(dt*state[7])*sin(state[1])*cos(dt*state[8]) + dt*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_8008001195612472608[26] = (-dt*sin(dt*state[8])*sin(state[1])*cos(dt*state[7]) - dt*sin(state[0])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_8008001195612472608[27] = 0;
   out_8008001195612472608[28] = 0;
   out_8008001195612472608[29] = 0;
   out_8008001195612472608[30] = 0;
   out_8008001195612472608[31] = 0;
   out_8008001195612472608[32] = 0;
   out_8008001195612472608[33] = 0;
   out_8008001195612472608[34] = 0;
   out_8008001195612472608[35] = 0;
   out_8008001195612472608[36] = ((sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8008001195612472608[37] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-sin(dt*state[7])*sin(state[2])*cos(state[0])*cos(state[1]) + sin(dt*state[8])*sin(state[0])*sin(state[2])*cos(dt*state[7])*cos(state[1]) - sin(state[1])*sin(state[2])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(-sin(dt*state[7])*cos(state[0])*cos(state[1])*cos(state[2]) + sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1])*cos(state[2]) - sin(state[1])*cos(dt*state[7])*cos(dt*state[8])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8008001195612472608[38] = ((-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (-sin(state[0])*sin(state[1])*sin(state[2]) - cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8008001195612472608[39] = 0;
   out_8008001195612472608[40] = 0;
   out_8008001195612472608[41] = 0;
   out_8008001195612472608[42] = 0;
   out_8008001195612472608[43] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(dt*(sin(state[0])*cos(state[2]) - sin(state[1])*sin(state[2])*cos(state[0]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*sin(state[2])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(dt*(-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8008001195612472608[44] = (dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*sin(state[2])*cos(dt*state[7])*cos(state[1]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + (dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[7])*cos(state[1])*cos(state[2]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8008001195612472608[45] = 0;
   out_8008001195612472608[46] = 0;
   out_8008001195612472608[47] = 0;
   out_8008001195612472608[48] = 0;
   out_8008001195612472608[49] = 0;
   out_8008001195612472608[50] = 0;
   out_8008001195612472608[51] = 0;
   out_8008001195612472608[52] = 0;
   out_8008001195612472608[53] = 0;
   out_8008001195612472608[54] = 0;
   out_8008001195612472608[55] = 0;
   out_8008001195612472608[56] = 0;
   out_8008001195612472608[57] = 1;
   out_8008001195612472608[58] = 0;
   out_8008001195612472608[59] = 0;
   out_8008001195612472608[60] = 0;
   out_8008001195612472608[61] = 0;
   out_8008001195612472608[62] = 0;
   out_8008001195612472608[63] = 0;
   out_8008001195612472608[64] = 0;
   out_8008001195612472608[65] = 0;
   out_8008001195612472608[66] = dt;
   out_8008001195612472608[67] = 0;
   out_8008001195612472608[68] = 0;
   out_8008001195612472608[69] = 0;
   out_8008001195612472608[70] = 0;
   out_8008001195612472608[71] = 0;
   out_8008001195612472608[72] = 0;
   out_8008001195612472608[73] = 0;
   out_8008001195612472608[74] = 0;
   out_8008001195612472608[75] = 0;
   out_8008001195612472608[76] = 1;
   out_8008001195612472608[77] = 0;
   out_8008001195612472608[78] = 0;
   out_8008001195612472608[79] = 0;
   out_8008001195612472608[80] = 0;
   out_8008001195612472608[81] = 0;
   out_8008001195612472608[82] = 0;
   out_8008001195612472608[83] = 0;
   out_8008001195612472608[84] = 0;
   out_8008001195612472608[85] = dt;
   out_8008001195612472608[86] = 0;
   out_8008001195612472608[87] = 0;
   out_8008001195612472608[88] = 0;
   out_8008001195612472608[89] = 0;
   out_8008001195612472608[90] = 0;
   out_8008001195612472608[91] = 0;
   out_8008001195612472608[92] = 0;
   out_8008001195612472608[93] = 0;
   out_8008001195612472608[94] = 0;
   out_8008001195612472608[95] = 1;
   out_8008001195612472608[96] = 0;
   out_8008001195612472608[97] = 0;
   out_8008001195612472608[98] = 0;
   out_8008001195612472608[99] = 0;
   out_8008001195612472608[100] = 0;
   out_8008001195612472608[101] = 0;
   out_8008001195612472608[102] = 0;
   out_8008001195612472608[103] = 0;
   out_8008001195612472608[104] = dt;
   out_8008001195612472608[105] = 0;
   out_8008001195612472608[106] = 0;
   out_8008001195612472608[107] = 0;
   out_8008001195612472608[108] = 0;
   out_8008001195612472608[109] = 0;
   out_8008001195612472608[110] = 0;
   out_8008001195612472608[111] = 0;
   out_8008001195612472608[112] = 0;
   out_8008001195612472608[113] = 0;
   out_8008001195612472608[114] = 1;
   out_8008001195612472608[115] = 0;
   out_8008001195612472608[116] = 0;
   out_8008001195612472608[117] = 0;
   out_8008001195612472608[118] = 0;
   out_8008001195612472608[119] = 0;
   out_8008001195612472608[120] = 0;
   out_8008001195612472608[121] = 0;
   out_8008001195612472608[122] = 0;
   out_8008001195612472608[123] = 0;
   out_8008001195612472608[124] = 0;
   out_8008001195612472608[125] = 0;
   out_8008001195612472608[126] = 0;
   out_8008001195612472608[127] = 0;
   out_8008001195612472608[128] = 0;
   out_8008001195612472608[129] = 0;
   out_8008001195612472608[130] = 0;
   out_8008001195612472608[131] = 0;
   out_8008001195612472608[132] = 0;
   out_8008001195612472608[133] = 1;
   out_8008001195612472608[134] = 0;
   out_8008001195612472608[135] = 0;
   out_8008001195612472608[136] = 0;
   out_8008001195612472608[137] = 0;
   out_8008001195612472608[138] = 0;
   out_8008001195612472608[139] = 0;
   out_8008001195612472608[140] = 0;
   out_8008001195612472608[141] = 0;
   out_8008001195612472608[142] = 0;
   out_8008001195612472608[143] = 0;
   out_8008001195612472608[144] = 0;
   out_8008001195612472608[145] = 0;
   out_8008001195612472608[146] = 0;
   out_8008001195612472608[147] = 0;
   out_8008001195612472608[148] = 0;
   out_8008001195612472608[149] = 0;
   out_8008001195612472608[150] = 0;
   out_8008001195612472608[151] = 0;
   out_8008001195612472608[152] = 1;
   out_8008001195612472608[153] = 0;
   out_8008001195612472608[154] = 0;
   out_8008001195612472608[155] = 0;
   out_8008001195612472608[156] = 0;
   out_8008001195612472608[157] = 0;
   out_8008001195612472608[158] = 0;
   out_8008001195612472608[159] = 0;
   out_8008001195612472608[160] = 0;
   out_8008001195612472608[161] = 0;
   out_8008001195612472608[162] = 0;
   out_8008001195612472608[163] = 0;
   out_8008001195612472608[164] = 0;
   out_8008001195612472608[165] = 0;
   out_8008001195612472608[166] = 0;
   out_8008001195612472608[167] = 0;
   out_8008001195612472608[168] = 0;
   out_8008001195612472608[169] = 0;
   out_8008001195612472608[170] = 0;
   out_8008001195612472608[171] = 1;
   out_8008001195612472608[172] = 0;
   out_8008001195612472608[173] = 0;
   out_8008001195612472608[174] = 0;
   out_8008001195612472608[175] = 0;
   out_8008001195612472608[176] = 0;
   out_8008001195612472608[177] = 0;
   out_8008001195612472608[178] = 0;
   out_8008001195612472608[179] = 0;
   out_8008001195612472608[180] = 0;
   out_8008001195612472608[181] = 0;
   out_8008001195612472608[182] = 0;
   out_8008001195612472608[183] = 0;
   out_8008001195612472608[184] = 0;
   out_8008001195612472608[185] = 0;
   out_8008001195612472608[186] = 0;
   out_8008001195612472608[187] = 0;
   out_8008001195612472608[188] = 0;
   out_8008001195612472608[189] = 0;
   out_8008001195612472608[190] = 1;
   out_8008001195612472608[191] = 0;
   out_8008001195612472608[192] = 0;
   out_8008001195612472608[193] = 0;
   out_8008001195612472608[194] = 0;
   out_8008001195612472608[195] = 0;
   out_8008001195612472608[196] = 0;
   out_8008001195612472608[197] = 0;
   out_8008001195612472608[198] = 0;
   out_8008001195612472608[199] = 0;
   out_8008001195612472608[200] = 0;
   out_8008001195612472608[201] = 0;
   out_8008001195612472608[202] = 0;
   out_8008001195612472608[203] = 0;
   out_8008001195612472608[204] = 0;
   out_8008001195612472608[205] = 0;
   out_8008001195612472608[206] = 0;
   out_8008001195612472608[207] = 0;
   out_8008001195612472608[208] = 0;
   out_8008001195612472608[209] = 1;
   out_8008001195612472608[210] = 0;
   out_8008001195612472608[211] = 0;
   out_8008001195612472608[212] = 0;
   out_8008001195612472608[213] = 0;
   out_8008001195612472608[214] = 0;
   out_8008001195612472608[215] = 0;
   out_8008001195612472608[216] = 0;
   out_8008001195612472608[217] = 0;
   out_8008001195612472608[218] = 0;
   out_8008001195612472608[219] = 0;
   out_8008001195612472608[220] = 0;
   out_8008001195612472608[221] = 0;
   out_8008001195612472608[222] = 0;
   out_8008001195612472608[223] = 0;
   out_8008001195612472608[224] = 0;
   out_8008001195612472608[225] = 0;
   out_8008001195612472608[226] = 0;
   out_8008001195612472608[227] = 0;
   out_8008001195612472608[228] = 1;
   out_8008001195612472608[229] = 0;
   out_8008001195612472608[230] = 0;
   out_8008001195612472608[231] = 0;
   out_8008001195612472608[232] = 0;
   out_8008001195612472608[233] = 0;
   out_8008001195612472608[234] = 0;
   out_8008001195612472608[235] = 0;
   out_8008001195612472608[236] = 0;
   out_8008001195612472608[237] = 0;
   out_8008001195612472608[238] = 0;
   out_8008001195612472608[239] = 0;
   out_8008001195612472608[240] = 0;
   out_8008001195612472608[241] = 0;
   out_8008001195612472608[242] = 0;
   out_8008001195612472608[243] = 0;
   out_8008001195612472608[244] = 0;
   out_8008001195612472608[245] = 0;
   out_8008001195612472608[246] = 0;
   out_8008001195612472608[247] = 1;
   out_8008001195612472608[248] = 0;
   out_8008001195612472608[249] = 0;
   out_8008001195612472608[250] = 0;
   out_8008001195612472608[251] = 0;
   out_8008001195612472608[252] = 0;
   out_8008001195612472608[253] = 0;
   out_8008001195612472608[254] = 0;
   out_8008001195612472608[255] = 0;
   out_8008001195612472608[256] = 0;
   out_8008001195612472608[257] = 0;
   out_8008001195612472608[258] = 0;
   out_8008001195612472608[259] = 0;
   out_8008001195612472608[260] = 0;
   out_8008001195612472608[261] = 0;
   out_8008001195612472608[262] = 0;
   out_8008001195612472608[263] = 0;
   out_8008001195612472608[264] = 0;
   out_8008001195612472608[265] = 0;
   out_8008001195612472608[266] = 1;
   out_8008001195612472608[267] = 0;
   out_8008001195612472608[268] = 0;
   out_8008001195612472608[269] = 0;
   out_8008001195612472608[270] = 0;
   out_8008001195612472608[271] = 0;
   out_8008001195612472608[272] = 0;
   out_8008001195612472608[273] = 0;
   out_8008001195612472608[274] = 0;
   out_8008001195612472608[275] = 0;
   out_8008001195612472608[276] = 0;
   out_8008001195612472608[277] = 0;
   out_8008001195612472608[278] = 0;
   out_8008001195612472608[279] = 0;
   out_8008001195612472608[280] = 0;
   out_8008001195612472608[281] = 0;
   out_8008001195612472608[282] = 0;
   out_8008001195612472608[283] = 0;
   out_8008001195612472608[284] = 0;
   out_8008001195612472608[285] = 1;
   out_8008001195612472608[286] = 0;
   out_8008001195612472608[287] = 0;
   out_8008001195612472608[288] = 0;
   out_8008001195612472608[289] = 0;
   out_8008001195612472608[290] = 0;
   out_8008001195612472608[291] = 0;
   out_8008001195612472608[292] = 0;
   out_8008001195612472608[293] = 0;
   out_8008001195612472608[294] = 0;
   out_8008001195612472608[295] = 0;
   out_8008001195612472608[296] = 0;
   out_8008001195612472608[297] = 0;
   out_8008001195612472608[298] = 0;
   out_8008001195612472608[299] = 0;
   out_8008001195612472608[300] = 0;
   out_8008001195612472608[301] = 0;
   out_8008001195612472608[302] = 0;
   out_8008001195612472608[303] = 0;
   out_8008001195612472608[304] = 1;
   out_8008001195612472608[305] = 0;
   out_8008001195612472608[306] = 0;
   out_8008001195612472608[307] = 0;
   out_8008001195612472608[308] = 0;
   out_8008001195612472608[309] = 0;
   out_8008001195612472608[310] = 0;
   out_8008001195612472608[311] = 0;
   out_8008001195612472608[312] = 0;
   out_8008001195612472608[313] = 0;
   out_8008001195612472608[314] = 0;
   out_8008001195612472608[315] = 0;
   out_8008001195612472608[316] = 0;
   out_8008001195612472608[317] = 0;
   out_8008001195612472608[318] = 0;
   out_8008001195612472608[319] = 0;
   out_8008001195612472608[320] = 0;
   out_8008001195612472608[321] = 0;
   out_8008001195612472608[322] = 0;
   out_8008001195612472608[323] = 1;
}
void h_4(double *state, double *unused, double *out_7737431102794949017) {
   out_7737431102794949017[0] = state[6] + state[9];
   out_7737431102794949017[1] = state[7] + state[10];
   out_7737431102794949017[2] = state[8] + state[11];
}
void H_4(double *state, double *unused, double *out_4301570167038856956) {
   out_4301570167038856956[0] = 0;
   out_4301570167038856956[1] = 0;
   out_4301570167038856956[2] = 0;
   out_4301570167038856956[3] = 0;
   out_4301570167038856956[4] = 0;
   out_4301570167038856956[5] = 0;
   out_4301570167038856956[6] = 1;
   out_4301570167038856956[7] = 0;
   out_4301570167038856956[8] = 0;
   out_4301570167038856956[9] = 1;
   out_4301570167038856956[10] = 0;
   out_4301570167038856956[11] = 0;
   out_4301570167038856956[12] = 0;
   out_4301570167038856956[13] = 0;
   out_4301570167038856956[14] = 0;
   out_4301570167038856956[15] = 0;
   out_4301570167038856956[16] = 0;
   out_4301570167038856956[17] = 0;
   out_4301570167038856956[18] = 0;
   out_4301570167038856956[19] = 0;
   out_4301570167038856956[20] = 0;
   out_4301570167038856956[21] = 0;
   out_4301570167038856956[22] = 0;
   out_4301570167038856956[23] = 0;
   out_4301570167038856956[24] = 0;
   out_4301570167038856956[25] = 1;
   out_4301570167038856956[26] = 0;
   out_4301570167038856956[27] = 0;
   out_4301570167038856956[28] = 1;
   out_4301570167038856956[29] = 0;
   out_4301570167038856956[30] = 0;
   out_4301570167038856956[31] = 0;
   out_4301570167038856956[32] = 0;
   out_4301570167038856956[33] = 0;
   out_4301570167038856956[34] = 0;
   out_4301570167038856956[35] = 0;
   out_4301570167038856956[36] = 0;
   out_4301570167038856956[37] = 0;
   out_4301570167038856956[38] = 0;
   out_4301570167038856956[39] = 0;
   out_4301570167038856956[40] = 0;
   out_4301570167038856956[41] = 0;
   out_4301570167038856956[42] = 0;
   out_4301570167038856956[43] = 0;
   out_4301570167038856956[44] = 1;
   out_4301570167038856956[45] = 0;
   out_4301570167038856956[46] = 0;
   out_4301570167038856956[47] = 1;
   out_4301570167038856956[48] = 0;
   out_4301570167038856956[49] = 0;
   out_4301570167038856956[50] = 0;
   out_4301570167038856956[51] = 0;
   out_4301570167038856956[52] = 0;
   out_4301570167038856956[53] = 0;
}
void h_10(double *state, double *unused, double *out_1860349417007148512) {
   out_1860349417007148512[0] = 9.8100000000000005*sin(state[1]) - state[4]*state[8] + state[5]*state[7] + state[12] + state[15];
   out_1860349417007148512[1] = -9.8100000000000005*sin(state[0])*cos(state[1]) + state[3]*state[8] - state[5]*state[6] + state[13] + state[16];
   out_1860349417007148512[2] = -9.8100000000000005*cos(state[0])*cos(state[1]) - state[3]*state[7] + state[4]*state[6] + state[14] + state[17];
}
void H_10(double *state, double *unused, double *out_1953500370452557282) {
   out_1953500370452557282[0] = 0;
   out_1953500370452557282[1] = 9.8100000000000005*cos(state[1]);
   out_1953500370452557282[2] = 0;
   out_1953500370452557282[3] = 0;
   out_1953500370452557282[4] = -state[8];
   out_1953500370452557282[5] = state[7];
   out_1953500370452557282[6] = 0;
   out_1953500370452557282[7] = state[5];
   out_1953500370452557282[8] = -state[4];
   out_1953500370452557282[9] = 0;
   out_1953500370452557282[10] = 0;
   out_1953500370452557282[11] = 0;
   out_1953500370452557282[12] = 1;
   out_1953500370452557282[13] = 0;
   out_1953500370452557282[14] = 0;
   out_1953500370452557282[15] = 1;
   out_1953500370452557282[16] = 0;
   out_1953500370452557282[17] = 0;
   out_1953500370452557282[18] = -9.8100000000000005*cos(state[0])*cos(state[1]);
   out_1953500370452557282[19] = 9.8100000000000005*sin(state[0])*sin(state[1]);
   out_1953500370452557282[20] = 0;
   out_1953500370452557282[21] = state[8];
   out_1953500370452557282[22] = 0;
   out_1953500370452557282[23] = -state[6];
   out_1953500370452557282[24] = -state[5];
   out_1953500370452557282[25] = 0;
   out_1953500370452557282[26] = state[3];
   out_1953500370452557282[27] = 0;
   out_1953500370452557282[28] = 0;
   out_1953500370452557282[29] = 0;
   out_1953500370452557282[30] = 0;
   out_1953500370452557282[31] = 1;
   out_1953500370452557282[32] = 0;
   out_1953500370452557282[33] = 0;
   out_1953500370452557282[34] = 1;
   out_1953500370452557282[35] = 0;
   out_1953500370452557282[36] = 9.8100000000000005*sin(state[0])*cos(state[1]);
   out_1953500370452557282[37] = 9.8100000000000005*sin(state[1])*cos(state[0]);
   out_1953500370452557282[38] = 0;
   out_1953500370452557282[39] = -state[7];
   out_1953500370452557282[40] = state[6];
   out_1953500370452557282[41] = 0;
   out_1953500370452557282[42] = state[4];
   out_1953500370452557282[43] = -state[3];
   out_1953500370452557282[44] = 0;
   out_1953500370452557282[45] = 0;
   out_1953500370452557282[46] = 0;
   out_1953500370452557282[47] = 0;
   out_1953500370452557282[48] = 0;
   out_1953500370452557282[49] = 0;
   out_1953500370452557282[50] = 1;
   out_1953500370452557282[51] = 0;
   out_1953500370452557282[52] = 0;
   out_1953500370452557282[53] = 1;
}
void h_13(double *state, double *unused, double *out_789734173392107736) {
   out_789734173392107736[0] = state[3];
   out_789734173392107736[1] = state[4];
   out_789734173392107736[2] = state[5];
}
void H_13(double *state, double *unused, double *out_4866172086720701060) {
   out_4866172086720701060[0] = 0;
   out_4866172086720701060[1] = 0;
   out_4866172086720701060[2] = 0;
   out_4866172086720701060[3] = 1;
   out_4866172086720701060[4] = 0;
   out_4866172086720701060[5] = 0;
   out_4866172086720701060[6] = 0;
   out_4866172086720701060[7] = 0;
   out_4866172086720701060[8] = 0;
   out_4866172086720701060[9] = 0;
   out_4866172086720701060[10] = 0;
   out_4866172086720701060[11] = 0;
   out_4866172086720701060[12] = 0;
   out_4866172086720701060[13] = 0;
   out_4866172086720701060[14] = 0;
   out_4866172086720701060[15] = 0;
   out_4866172086720701060[16] = 0;
   out_4866172086720701060[17] = 0;
   out_4866172086720701060[18] = 0;
   out_4866172086720701060[19] = 0;
   out_4866172086720701060[20] = 0;
   out_4866172086720701060[21] = 0;
   out_4866172086720701060[22] = 1;
   out_4866172086720701060[23] = 0;
   out_4866172086720701060[24] = 0;
   out_4866172086720701060[25] = 0;
   out_4866172086720701060[26] = 0;
   out_4866172086720701060[27] = 0;
   out_4866172086720701060[28] = 0;
   out_4866172086720701060[29] = 0;
   out_4866172086720701060[30] = 0;
   out_4866172086720701060[31] = 0;
   out_4866172086720701060[32] = 0;
   out_4866172086720701060[33] = 0;
   out_4866172086720701060[34] = 0;
   out_4866172086720701060[35] = 0;
   out_4866172086720701060[36] = 0;
   out_4866172086720701060[37] = 0;
   out_4866172086720701060[38] = 0;
   out_4866172086720701060[39] = 0;
   out_4866172086720701060[40] = 0;
   out_4866172086720701060[41] = 1;
   out_4866172086720701060[42] = 0;
   out_4866172086720701060[43] = 0;
   out_4866172086720701060[44] = 0;
   out_4866172086720701060[45] = 0;
   out_4866172086720701060[46] = 0;
   out_4866172086720701060[47] = 0;
   out_4866172086720701060[48] = 0;
   out_4866172086720701060[49] = 0;
   out_4866172086720701060[50] = 0;
   out_4866172086720701060[51] = 0;
   out_4866172086720701060[52] = 0;
   out_4866172086720701060[53] = 0;
}
void h_14(double *state, double *unused, double *out_4724451211097416944) {
   out_4724451211097416944[0] = state[6];
   out_4724451211097416944[1] = state[7];
   out_4724451211097416944[2] = state[8];
}
void H_14(double *state, double *unused, double *out_1218781734743484660) {
   out_1218781734743484660[0] = 0;
   out_1218781734743484660[1] = 0;
   out_1218781734743484660[2] = 0;
   out_1218781734743484660[3] = 0;
   out_1218781734743484660[4] = 0;
   out_1218781734743484660[5] = 0;
   out_1218781734743484660[6] = 1;
   out_1218781734743484660[7] = 0;
   out_1218781734743484660[8] = 0;
   out_1218781734743484660[9] = 0;
   out_1218781734743484660[10] = 0;
   out_1218781734743484660[11] = 0;
   out_1218781734743484660[12] = 0;
   out_1218781734743484660[13] = 0;
   out_1218781734743484660[14] = 0;
   out_1218781734743484660[15] = 0;
   out_1218781734743484660[16] = 0;
   out_1218781734743484660[17] = 0;
   out_1218781734743484660[18] = 0;
   out_1218781734743484660[19] = 0;
   out_1218781734743484660[20] = 0;
   out_1218781734743484660[21] = 0;
   out_1218781734743484660[22] = 0;
   out_1218781734743484660[23] = 0;
   out_1218781734743484660[24] = 0;
   out_1218781734743484660[25] = 1;
   out_1218781734743484660[26] = 0;
   out_1218781734743484660[27] = 0;
   out_1218781734743484660[28] = 0;
   out_1218781734743484660[29] = 0;
   out_1218781734743484660[30] = 0;
   out_1218781734743484660[31] = 0;
   out_1218781734743484660[32] = 0;
   out_1218781734743484660[33] = 0;
   out_1218781734743484660[34] = 0;
   out_1218781734743484660[35] = 0;
   out_1218781734743484660[36] = 0;
   out_1218781734743484660[37] = 0;
   out_1218781734743484660[38] = 0;
   out_1218781734743484660[39] = 0;
   out_1218781734743484660[40] = 0;
   out_1218781734743484660[41] = 0;
   out_1218781734743484660[42] = 0;
   out_1218781734743484660[43] = 0;
   out_1218781734743484660[44] = 1;
   out_1218781734743484660[45] = 0;
   out_1218781734743484660[46] = 0;
   out_1218781734743484660[47] = 0;
   out_1218781734743484660[48] = 0;
   out_1218781734743484660[49] = 0;
   out_1218781734743484660[50] = 0;
   out_1218781734743484660[51] = 0;
   out_1218781734743484660[52] = 0;
   out_1218781734743484660[53] = 0;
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

void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_4, H_4, NULL, in_z, in_R, in_ea, MAHA_THRESH_4);
}
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_10, H_10, NULL, in_z, in_R, in_ea, MAHA_THRESH_10);
}
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_13, H_13, NULL, in_z, in_R, in_ea, MAHA_THRESH_13);
}
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_14, H_14, NULL, in_z, in_R, in_ea, MAHA_THRESH_14);
}
void pose_err_fun(double *nom_x, double *delta_x, double *out_6559889321615377044) {
  err_fun(nom_x, delta_x, out_6559889321615377044);
}
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_3866481561878613103) {
  inv_err_fun(nom_x, true_x, out_3866481561878613103);
}
void pose_H_mod_fun(double *state, double *out_3547409164984144349) {
  H_mod_fun(state, out_3547409164984144349);
}
void pose_f_fun(double *state, double dt, double *out_5237042382847241678) {
  f_fun(state,  dt, out_5237042382847241678);
}
void pose_F_fun(double *state, double dt, double *out_8008001195612472608) {
  F_fun(state,  dt, out_8008001195612472608);
}
void pose_h_4(double *state, double *unused, double *out_7737431102794949017) {
  h_4(state, unused, out_7737431102794949017);
}
void pose_H_4(double *state, double *unused, double *out_4301570167038856956) {
  H_4(state, unused, out_4301570167038856956);
}
void pose_h_10(double *state, double *unused, double *out_1860349417007148512) {
  h_10(state, unused, out_1860349417007148512);
}
void pose_H_10(double *state, double *unused, double *out_1953500370452557282) {
  H_10(state, unused, out_1953500370452557282);
}
void pose_h_13(double *state, double *unused, double *out_789734173392107736) {
  h_13(state, unused, out_789734173392107736);
}
void pose_H_13(double *state, double *unused, double *out_4866172086720701060) {
  H_13(state, unused, out_4866172086720701060);
}
void pose_h_14(double *state, double *unused, double *out_4724451211097416944) {
  h_14(state, unused, out_4724451211097416944);
}
void pose_H_14(double *state, double *unused, double *out_1218781734743484660) {
  H_14(state, unused, out_1218781734743484660);
}
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt) {
  predict(in_x, in_P, in_Q, dt);
}
}

const EKF pose = {
  .name = "pose",
  .kinds = { 4, 10, 13, 14 },
  .feature_kinds = {  },
  .f_fun = pose_f_fun,
  .F_fun = pose_F_fun,
  .err_fun = pose_err_fun,
  .inv_err_fun = pose_inv_err_fun,
  .H_mod_fun = pose_H_mod_fun,
  .predict = pose_predict,
  .hs = {
    { 4, pose_h_4 },
    { 10, pose_h_10 },
    { 13, pose_h_13 },
    { 14, pose_h_14 },
  },
  .Hs = {
    { 4, pose_H_4 },
    { 10, pose_H_10 },
    { 13, pose_H_13 },
    { 14, pose_H_14 },
  },
  .updates = {
    { 4, pose_update_4 },
    { 10, pose_update_10 },
    { 13, pose_update_13 },
    { 14, pose_update_14 },
  },
  .Hes = {
  },
  .sets = {
  },
  .extra_routines = {
  },
};

ekf_lib_init(pose)
