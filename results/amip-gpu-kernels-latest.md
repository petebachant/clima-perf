# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-08 nightly, [build 1676](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1676) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `d6268062`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 7,222 ms of GPU kernel time in all. The top 25 of 317 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `copyto_by_slices` | `ClimaCore src_Operators_broadcast.jl:310` | 14.0 | 1,011.1 | 20,680 | 48.9 |
| 2 | `set_environment_1m_tendency` | `ClimaAtmos src_cache_microphysics_cache.jl:1413` | 10.6 | 765.5 | 120 | 6,378.9 |
| 3 | `add_draft_tendencies` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:73` | 7.5 | 543.7 | 80 | 6,796.1 |
| 4 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2785` | 6.8 | 490.3 | 80 | 6,129.3 |
| 5 | `single_field_solve` | `ClimaCore src_MatrixFields_single_field_solver.jl:154` | 5.6 | 401.4 | 5,760 | 69.7 |
| 6 | `set_precipitation_velocities` | `ClimaAtmos src_cache_microphysics_cache.jl:351` | 4.7 | 342.0 | 200 | 1,710.1 |
| 7 | `lw_group_solve_CUDA` |  | 3.4 | 244.6 | 1 | 244,564.1 |
| 8 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:67` | 2.8 | 203.1 | 5,760 | 35.3 |
| 9 | `sw_group_solve_CUDA` |  | 2.7 | 192.5 | 1 | 192,486.2 |
| 10 | `edmfx_sgs_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:433` | 2.6 | 191.2 | 80 | 2,390.1 |
| 11 | `update_sgs_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2061` | 1.7 | 125.7 | 80 | 1,571.8 |
| 12 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:816` | 1.7 | 119.4 | 320 | 373.1 |
| 13 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:487` | 1.5 | 107.9 | 80 | 1,349.1 |
| 14 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2630` | 1.3 | 95.0 | 80 | 1,187.5 |
| 15 | `solve_columns_in_loops` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:812` | 1.3 | 91.4 | 1,040 | 87.9 |
| 16 | `fill_column_max` | `ClimaAtmos src_cache_microphysics_cache.jl:93` | 1.2 | 90.1 | 1,200 | 75.0 |
| 17 | `set_prognostic_edmf_nonequilibrium_quantities` |  | 1.1 | 80.6 | 160 | 503.9 |
| 18 | `set_covariance_cache_loop` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:832` | 1.0 | 74.6 | 120 | 621.3 |
| 19 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:880` | 1.0 | 71.4 | 320 | 223.1 |
| 20 | `water_coupled_solve` | `ClimaAtmos src_prognostic_equations_implicit_water_coupled_solve.jl:123` | 0.9 | 67.2 | 3,520 | 19.1 |
| 21 | `horizontal_advection_tendency` |  | 0.9 | 67.2 | 40 | 1,679.4 |
| 22 | `update_sgs_u__and__a_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:3026` | 0.9 | 65.2 | 80 | 815.1 |
| 23 | `set_updraft_microphysics_tendency_cache` | `ClimaAtmos src_cache_microphysics_cache.jl:1787` | 0.8 | 60.2 | 40 | 1,504.7 |
| 24 | `implicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:407` | 0.8 | 56.9 | 80 | 711.8 |
| 25 | `update_diffusion_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1568` | 0.8 | 56.1 | 80 | 700.9 |
