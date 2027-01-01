// Joi 6.9.3 — curiosita_dati.hpp: scritto da strumenti/curiosita693.py (Multi-Session Chat, MIT; 17878 persone): classi latenti, probabilita' dei valori e pesi θ dell'energia delle domande. GPL-3.0.
#pragma once
namespace joi {
static const int CU_K = 4, CU_N = 50, CU_A = 16;   // le prime 16 caratteristiche si possono chiedere; figli e coppia no
static const char* const CU_ATT[] = {"animali", "lavoro", "musica", "sport", "cibo", "cucina", "lettura", "film", "giochi", "strumento", "viaggi", "luogo", "arte", "fratelli", "colore", "giardino", "figli", "coppia"};
static const int CU_NV[] = {4, 3, 5, 3, 5, 2, 2, 2, 2, 2, 2, 3, 2, 2, 5, 2, 2, 2};
static const float CU_W[] = {0.2534f, 0.2592f, 0.2475f, 0.2399f};
static const float CU_T[][50] = {{0.451f, 0.132f, 0.016f, 0.400f, 0.134f, 0.808f, 0.058f, 0.484f, 0.111f, 0.179f, 0.095f, 0.131f, 0.436f, 0.168f, 0.396f, 0.444f, 0.243f, 0.166f, 0.072f, 0.076f, 0.721f, 0.279f, 0.914f, 0.086f, 0.917f, 0.083f, 0.841f, 0.159f, 0.453f, 0.547f, 0.548f, 0.452f, 0.782f, 0.073f, 0.145f, 0.819f, 0.181f, 0.689f, 0.311f, 0.300f, 0.041f, 0.094f, 0.448f, 0.117f, 0.770f, 0.230f, 0.246f, 0.754f, 0.172f, 0.828f},
 {0.367f, 0.126f, 0.040f, 0.467f, 0.484f, 0.415f, 0.101f, 0.585f, 0.106f, 0.207f, 0.047f, 0.055f, 0.077f, 0.114f, 0.809f, 0.589f, 0.128f, 0.047f, 0.113f, 0.124f, 0.959f, 0.041f, 0.786f, 0.214f, 0.906f, 0.094f, 0.758f, 0.242f, 0.721f, 0.279f, 0.656f, 0.344f, 0.599f, 0.068f, 0.333f, 0.878f, 0.122f, 0.532f, 0.468f, 0.202f, 0.145f, 0.082f, 0.482f, 0.089f, 0.744f, 0.256f, 0.453f, 0.547f, 0.461f, 0.539f},
 {0.304f, 0.277f, 0.026f, 0.392f, 0.193f, 0.683f, 0.124f, 0.490f, 0.087f, 0.278f, 0.089f, 0.055f, 0.231f, 0.343f, 0.426f, 0.228f, 0.100f, 0.174f, 0.073f, 0.425f, 0.957f, 0.043f, 0.903f, 0.097f, 0.878f, 0.122f, 0.663f, 0.337f, 0.578f, 0.422f, 0.909f, 0.091f, 0.533f, 0.082f, 0.385f, 0.899f, 0.101f, 0.545f, 0.455f, 0.359f, 0.043f, 0.071f, 0.365f, 0.162f, 0.755f, 0.245f, 0.494f, 0.506f, 0.474f, 0.526f},
 {0.243f, 0.085f, 0.136f, 0.536f, 0.209f, 0.664f, 0.127f, 0.491f, 0.056f, 0.098f, 0.212f, 0.143f, 0.113f, 0.091f, 0.796f, 0.293f, 0.359f, 0.223f, 0.049f, 0.076f, 0.907f, 0.093f, 0.850f, 0.150f, 0.941f, 0.059f, 0.816f, 0.184f, 0.764f, 0.236f, 0.730f, 0.270f, 0.376f, 0.403f, 0.221f, 0.945f, 0.056f, 0.446f, 0.554f, 0.183f, 0.085f, 0.151f, 0.517f, 0.064f, 0.644f, 0.356f, 0.557f, 0.443f, 0.570f, 0.430f}};
static const float CU_TH[] = {0.671f, 1.664f, -1.935f, 1.979f, -0.713f};   // informazione attesa, gia' nota, chiusa, pertinente, pertinente e nota
}
