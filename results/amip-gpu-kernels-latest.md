# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-03 nightly, [build 1671](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1671) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `231721c7`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 6,144 ms of GPU kernel time in all. The top 25 of 326 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `copyto_by_slices` | `ClimaCore src_Operators_broadcast.jl:310` | 17.0 | 1,042.7 | 20,920 | 49.8 |
| 2 | `set_environment_1m_tendency` | `ClimaAtmos src_cache_microphysics_cache.jl:1375` | 10.9 | 670.5 | 120 | 5,587.2 |
| 3 | `single_field_solve` | `ClimaCore src_MatrixFields_single_field_solver.jl:154` | 6.8 | 417.0 | 5,760 | 72.4 |
| 4 | `set_precipitation_velocities` | `ClimaAtmos src_cache_microphysics_cache.jl:336` | 6.2 | 377.9 | 200 | 1,889.7 |
| 5 | `lw_group_optics_CUDA` |  | 3.9 | 239.7 | 16 | 14,979.7 |
| 6 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:67` | 3.3 | 203.1 | 5,760 | 35.3 |
| 7 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:806` | 2.0 | 120.7 | 320 | 377.1 |
| 8 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:402` | 1.9 | 113.8 | 80 | 1,422.1 |
| 9 | `sw_group_optics_CUDA` |  | 1.8 | 110.6 | 14 | 7,902.3 |
| 10 | `edmfx_sgs_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:427` | 1.7 | 106.1 | 80 | 1,325.7 |
| 11 | `update_sgs_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2050` | 1.6 | 100.0 | 80 | 1,249.9 |
| 12 | `fill_column_max` | `ClimaAtmos src_cache_microphysics_cache.jl:93` | 1.6 | 96.6 | 1,200 | 80.5 |
| 13 | `solve_columns_in_loops` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:811` | 1.6 | 95.7 | 1,040 | 92.0 |
| 14 | `set_covariance_cache_loop` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:793` | 1.5 | 90.8 | 120 | 757.0 |
| 15 | `lw_group_sweeps_CUDA` |  | 1.4 | 84.8 | 16 | 5,303.1 |
| 16 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2548` | 1.3 | 82.4 | 80 | 1,030.1 |
| 17 | `horizontal_advection_tendency` |  | 1.1 | 66.2 | 40 | 1,653.8 |
| 18 | `update_sgs_u__and__a_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2933` | 1.1 | 65.2 | 80 | 815.5 |
| 19 | `sw_group_sweeps_CUDA` |  | 1.0 | 60.3 | 14 | 4,304.5 |
| 20 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:870` | 1.0 | 59.2 | 320 | 185.0 |
| 21 | `set_implicit_precomputed_quantities_core` |  | 0.9 | 57.6 | 320 | 180.1 |
| 22 | `implicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:353` | 0.9 | 57.5 | 80 | 719.2 |
| 23 | `update_diffusion_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1568` | 0.9 | 54.2 | 80 | 677.8 |
| 24 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2691` | 0.9 | 53.1 | 80 | 663.6 |
| 25 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:123` | 0.8 | 51.2 | 3,520 | 14.6 |
