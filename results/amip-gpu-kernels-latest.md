# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-09 nightly, [build 1679](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1679) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `d6268062`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 6,124 ms of GPU kernel time in all. The top 25 of 399 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `set_environment_1m_tendency` | `ClimaAtmos src_cache_microphysics_cache.jl:1391` | 10.1 | 620.2 | 120 | 5,168.0 |
| 2 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2785` | 6.6 | 405.6 | 80 | 5,070.2 |
| 3 | `add_draft_tendencies` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:73` | 6.4 | 393.8 | 80 | 4,922.9 |
| 4 | `single_field_solve` | `ClimaCore src_MatrixFields_single_field_solver.jl:154` | 5.4 | 327.7 | 5,760 | 56.9 |
| 5 | `set_precipitation_velocities` | `ClimaAtmos src_cache_microphysics_cache.jl:335` | 4.7 | 284.8 | 200 | 1,423.9 |
| 6 | `(anonymous)` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:454` | 3.7 | 226.9 | 2,160 | 105.0 |
| 7 | `lw_group_solve_CUDA` |  | 3.3 | 202.8 | 1 | 202,821.8 |
| 8 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:94` | 3.2 | 195.7 | 6,400 | 30.6 |
| 9 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:67` | 3.2 | 194.0 | 5,760 | 33.7 |
| 10 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:132` | 2.9 | 176.9 | 7,840 | 22.6 |
| 11 | `sw_group_solve_CUDA` |  | 2.6 | 157.4 | 1 | 157,357.2 |
| 12 | `edmfx_sgs_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:433` | 2.5 | 153.2 | 80 | 1,915.2 |
| 13 | `(anonymous)` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:480` | 2.0 | 122.6 | 1,840 | 66.7 |
| 14 | `update_sgs_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2061` | 1.6 | 100.9 | 80 | 1,261.4 |
| 15 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:816` | 1.6 | 98.2 | 320 | 306.9 |
| 16 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:487` | 1.5 | 90.3 | 80 | 1,129.2 |
| 17 | `predict_sgs_tracers` | `ClimaAtmos src_prognostic_equations_implicit_initialize_implicit_problem.jl:500` | 1.4 | 85.6 | 40 | 2,140.6 |
| 18 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2630` | 1.3 | 80.5 | 80 | 1,006.0 |
| 19 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:114` | 1.3 | 77.7 | 1,920 | 40.5 |
| 20 | `solve_columns_in_loops` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:812` | 1.2 | 74.7 | 1,040 | 71.9 |
| 21 | `fill_column_max` | `ClimaAtmos src_cache_microphysics_cache.jl:93` | 1.2 | 73.7 | 1,200 | 61.4 |
| 22 | `set_covariance_cache_loop` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:832` | 1.1 | 65.4 | 120 | 544.9 |
| 23 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:399` | 1.0 | 63.7 | 160 | 398.4 |
| 24 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 1.0 | 58.8 | 40 | 1,469.7 |
| 25 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:123` | 0.9 | 57.7 | 3,520 | 16.4 |
