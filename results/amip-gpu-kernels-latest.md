# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-11 nightly, [build 1683](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1683) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `5ea5b0fd`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 4,582 ms of GPU kernel time in all. The top 25 of 322 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `field_matrix_solve` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:185` | 18.7 | 854.6 | 140 | 6,104.3 |
| 2 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:992` | 10.9 | 497.4 | 80 | 6,217.6 |
| 3 | `set_environment_1m_tendency` | `ClimaAtmos src_cache_microphysics_cache.jl:1420` | 9.1 | 417.3 | 120 | 3,477.8 |
| 4 | `edmfx_sgs_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:428` | 3.8 | 172.7 | 80 | 2,158.3 |
| 5 | `update_sgs_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2432` | 3.7 | 168.8 | 80 | 2,109.7 |
| 6 | `set_precipitation_velocities` | `ClimaAtmos src_cache_microphysics_cache.jl:341` | 3.3 | 153.2 | 120 | 1,276.5 |
| 7 | `update_diffusion_and_sgs_mass_flux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1786` | 3.1 | 140.9 | 80 | 1,761.2 |
| 8 | `edmfx_entr_and_mass_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:143` | 2.9 | 130.6 | 80 | 1,632.7 |
| 9 | `update_implicit_microphysics_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_implicit_microphysics_jacobian.jl:221` | 2.3 | 105.7 | 80 | 1,321.2 |
| 10 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:581` | 2.1 | 97.2 | 80 | 1,215.5 |
| 11 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:822` | 1.9 | 88.5 | 160 | 553.1 |
| 12 | `group_solve_CUDA` |  | 1.8 | 84.0 | 1 | 84,032.5 |
| 13 | `predict_sgs_tracers` | `ClimaAtmos src_prognostic_equations_implicit_initialize_implicit_problem.jl:491` | 1.8 | 81.1 | 40 | 2,028.3 |
| 14 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:408` | 1.6 | 73.1 | 160 | 456.6 |
| 15 | `implicit_vertical_transport_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:418` | 1.5 | 70.7 | 80 | 883.2 |
| 16 | `set_covariance_cache_loop` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:809` | 1.5 | 69.1 | 120 | 575.4 |
| 17 | `group_solve_CUDA` |  | 1.5 | 67.5 | 1 | 67,505.6 |
| 18 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 1.5 | 67.2 | 40 | 1,680.1 |
| 19 | `set_updraft_microphysics_tendency_cache` | `ClimaAtmos src_cache_microphysics_cache.jl:1802` | 1.3 | 60.1 | 40 | 1,501.4 |
| 20 | `update_sgs_u__and__a_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2949` | 1.3 | 60.0 | 80 | 749.9 |
| 21 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:745` | 1.2 | 56.1 | 80 | 701.9 |
| 22 | `vertical_advection_of_water_tendency` | `ClimaAtmos src_prognostic_equations_water_advection.jl:98` | 1.1 | 50.3 | 80 | 628.2 |
| 23 | `implicit_u__and_updraft_tendency` | `ClimaAtmos src_prognostic_equations_updraft_tendency.jl:463` | 0.9 | 42.8 | 80 | 534.7 |
| 24 | `update_sedimentation_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1422` | 0.9 | 41.3 | 80 | 516.6 |
| 25 | `weighted_dss_internal` | `ClimaCore src_Spaces_dss.jl:184` | 0.8 | 38.6 | 800 | 48.2 |
