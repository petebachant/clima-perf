# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-16 nightly, [build 1693](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1693) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `6277d075`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 3,831 ms of GPU kernel time in all. The top 25 of 321 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `field_matrix_solve` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:185` | 18.8 | 718.6 | 140 | 5,132.6 |
| 2 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:992` | 10.7 | 408.2 | 80 | 5,102.1 |
| 3 | `set_environment_1m_tendency` | `ClimaAtmos src_cache_microphysics_cache.jl:1420` | 9.0 | 346.1 | 120 | 2,884.4 |
| 4 | `edmfx_sgs_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:426` | 3.8 | 144.9 | 80 | 1,811.0 |
| 5 | `update_sgs_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2432` | 3.7 | 143.1 | 80 | 1,788.6 |
| 6 | `set_precipitation_velocities` | `ClimaAtmos src_cache_microphysics_cache.jl:341` | 3.3 | 128.0 | 120 | 1,067.0 |
| 7 | `update_diffusion_and_sgs_mass_flux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1786` | 3.1 | 119.0 | 80 | 1,487.2 |
| 8 | `edmfx_entr_and_mass_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:143` | 2.9 | 111.3 | 80 | 1,391.3 |
| 9 | `update_implicit_microphysics_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_implicit_microphysics_jacobian.jl:221` | 2.3 | 89.6 | 80 | 1,119.5 |
| 10 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:581` | 2.1 | 82.3 | 80 | 1,028.3 |
| 11 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:820` | 1.9 | 73.0 | 160 | 456.6 |
| 12 | `group_solve_CUDA` |  | 1.9 | 70.9 | 1 | 70,940.0 |
| 13 | `predict_sgs_tracers` | `ClimaAtmos src_prognostic_equations_implicit_initialize_implicit_problem.jl:491` | 1.8 | 70.5 | 40 | 1,762.0 |
| 14 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:408` | 1.7 | 64.8 | 160 | 405.2 |
| 15 | `implicit_vertical_transport_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:418` | 1.6 | 61.5 | 80 | 769.4 |
| 16 | `group_solve_CUDA` |  | 1.6 | 59.6 | 1 | 59,586.0 |
| 17 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 1.5 | 58.9 | 40 | 1,473.4 |
| 18 | `set_covariance_cache_loop` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:821` | 1.5 | 57.2 | 120 | 476.4 |
| 19 | `update_sgs_u__and__a_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2949` | 1.3 | 51.1 | 80 | 639.3 |
| 20 | `set_updraft_microphysics_tendency_cache` | `ClimaAtmos src_cache_microphysics_cache.jl:1802` | 1.3 | 50.3 | 40 | 1,257.0 |
| 21 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:745` | 1.3 | 48.2 | 80 | 602.7 |
| 22 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 1.2 | 45.3 | 720 | 63.0 |
| 23 | `vertical_advection_of_water_tendency` | `ClimaAtmos src_prognostic_equations_water_advection.jl:98` | 1.1 | 43.5 | 80 | 543.6 |
| 24 | `implicit_u__and_updraft_tendency` | `ClimaAtmos src_prognostic_equations_updraft_tendency.jl:463` | 1.0 | 36.5 | 80 | 456.0 |
| 25 | `update_sedimentation_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1422` | 0.9 | 36.0 | 80 | 450.0 |
