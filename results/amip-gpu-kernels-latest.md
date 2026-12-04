# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-04 nightly, [build 1675](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1675) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `96e147d2`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 6,130 ms of GPU kernel time in all. The top 25 of 325 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `copyto_by_slices` | `ClimaCore src_Operators_broadcast.jl:310` | 16.5 | 1,010.2 | 20,600 | 49.0 |
| 2 | `set_environment_1m_tendency` | `ClimaAtmos src_cache_microphysics_cache.jl:1375` | 10.9 | 666.8 | 120 | 5,557.0 |
| 3 | `single_field_solve` | `ClimaCore src_MatrixFields_single_field_solver.jl:154` | 6.8 | 416.1 | 5,760 | 72.2 |
| 4 | `set_precipitation_velocities` | `ClimaAtmos src_cache_microphysics_cache.jl:336` | 6.1 | 376.0 | 200 | 1,880.2 |
| 5 | `lw_group_optics_CUDA` |  | 3.9 | 238.7 | 16 | 14,916.2 |
| 6 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:67` | 3.3 | 203.1 | 5,760 | 35.3 |
| 7 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:806` | 2.0 | 119.9 | 320 | 374.8 |
| 8 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:402` | 1.8 | 113.4 | 80 | 1,417.4 |
| 9 | `sw_group_optics_CUDA` |  | 1.8 | 110.5 | 14 | 7,890.1 |
| 10 | `edmfx_sgs_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:427` | 1.7 | 105.6 | 80 | 1,319.6 |
| 11 | `update_sgs_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2050` | 1.6 | 99.1 | 80 | 1,239.0 |
| 12 | `fill_column_max` | `ClimaAtmos src_cache_microphysics_cache.jl:93` | 1.6 | 96.2 | 1,200 | 80.2 |
| 13 | `solve_columns_in_loops` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:811` | 1.6 | 95.4 | 1,040 | 91.8 |
| 14 | `set_covariance_cache_loop` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:789` | 1.5 | 90.1 | 120 | 750.6 |
| 15 | `lw_group_sweeps_CUDA` |  | 1.4 | 84.8 | 16 | 5,301.9 |
| 16 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2548` | 1.3 | 82.3 | 80 | 1,028.2 |
| 17 | `horizontal_advection_tendency` |  | 1.1 | 66.0 | 40 | 1,651.1 |
| 18 | `update_sgs_u__and__a_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2933` | 1.1 | 65.2 | 80 | 814.9 |
| 19 | `sw_group_sweeps_CUDA` |  | 1.0 | 60.4 | 14 | 4,311.4 |
| 20 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:870` | 1.0 | 59.1 | 320 | 184.7 |
| 21 | `set_implicit_precomputed_quantities_core` |  | 0.9 | 57.5 | 320 | 179.8 |
| 22 | `implicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:353` | 0.9 | 57.4 | 80 | 717.0 |
| 23 | `update_diffusion_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1568` | 0.9 | 54.1 | 80 | 675.7 |
| 24 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2691` | 0.9 | 52.9 | 80 | 661.0 |
| 25 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:123` | 0.8 | 51.0 | 3,520 | 14.5 |
