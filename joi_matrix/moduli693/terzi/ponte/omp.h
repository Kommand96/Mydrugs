#pragma once
// Ponte di Joi: nella pagina si usa un solo filo di esecuzione.
inline int omp_get_num_threads() { return 1; } inline int omp_get_max_threads() { return 1; } inline int omp_get_thread_num() { return 0; } inline void omp_set_num_threads(int) {}
