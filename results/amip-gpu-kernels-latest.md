# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-15 nightly, [build 1691](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1691) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `3a75bf7f`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 3,843 ms of GPU kernel time in all. The top 25 of 319 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `field_matrix_solve` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:185` | 18.7 | 720.2 | 140 | 5,144.4 |
| 2 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:992` | 10.7 | 409.8 | 80 | 5,122.5 |
| 3 | `set_environment_1m_tendency` | `ClimaAtmos src_cache_microphysics_cache.jl:1420` | 9.0 | 347.5 | 120 | 2,895.7 |
| 4 | `edmfx_sgs_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:426` | 3.8 | 145.3 | 80 | 1,816.8 |
| 5 | `update_sgs_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2432` | 3.7 | 143.1 | 80 | 1,789.2 |
| 6 | `set_precipitation_velocities` | `ClimaAtmos src_cache_microphysics_cache.jl:341` | 3.3 | 128.5 | 120 | 1,071.1 |
| 7 | `update_diffusion_and_sgs_mass_flux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1786` | 3.1 | 119.2 | 80 | 1,489.5 |
| 8 | `edmfx_entr_and_mass_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:143` | 2.9 | 111.6 | 80 | 1,395.2 |
| 9 | `update_implicit_microphysics_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_implicit_microphysics_jacobian.jl:221` | 2.3 | 89.5 | 80 | 1,118.5 |
| 10 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:581` | 2.2 | 82.7 | 80 | 1,033.3 |
| 11 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:820` | 1.9 | 73.3 | 160 | 458.4 |
| 12 | `group_solve_CUDA` |  | 1.8 | 70.9 | 1 | 70,917.4 |
| 13 | `predict_sgs_tracers` | `ClimaAtmos src_prognostic_equations_implicit_initialize_implicit_problem.jl:491` | 1.8 | 70.8 | 40 | 1,770.5 |
| 14 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:408` | 1.7 | 64.9 | 160 | 405.4 |
| 15 | `implicit_vertical_transport_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:418` | 1.6 | 61.7 | 80 | 771.2 |
| 16 | `group_solve_CUDA` |  | 1.5 | 59.3 | 1 | 59,313.8 |
| 17 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 1.5 | 59.2 | 40 | 1,480.0 |
| 18 | `set_covariance_cache_loop` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:809` | 1.5 | 57.4 | 120 | 478.0 |
| 19 | `update_sgs_u__and__a_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2949` | 1.3 | 51.3 | 80 | 641.2 |
| 20 | `set_updraft_microphysics_tendency_cache` | `ClimaAtmos src_cache_microphysics_cache.jl:1802` | 1.3 | 50.5 | 40 | 1,261.5 |
| 21 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:745` | 1.3 | 48.3 | 80 | 604.1 |
| 22 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 1.2 | 45.4 | 720 | 63.1 |
| 23 | `vertical_advection_of_water_tendency` | `ClimaAtmos src_prognostic_equations_water_advection.jl:98` | 1.1 | 43.5 | 80 | 544.3 |
| 24 | `implicit_u__and_updraft_tendency` | `ClimaAtmos src_prognostic_equations_updraft_tendency.jl:463` | 1.0 | 36.6 | 80 | 457.3 |
| 25 | `update_sedimentation_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1422` | 0.9 | 36.1 | 80 | 451.5 |
