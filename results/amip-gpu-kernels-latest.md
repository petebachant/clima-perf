# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-18 nightly, [build 1701](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1701) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `babaa985`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 3,093 ms of GPU kernel time in all. The top 25 of 302 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `(anonymous)` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_compaction_1m.jl:118` | 47.2 | 1,460.0 | 20 | 72,997.8 |
| 2 | `launch_column_kernel` | `ClimaAtmos src_prognostic_equations_column_physics_edmf_step.jl:376` | 11.2 | 346.8 | 320 | 1,083.8 |
| 3 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 3.8 | 117.6 | 80 | 1,469.4 |
| 4 | `launch_cov_cache_cf_edmf` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:1785` | 2.6 | 80.8 | 60 | 1,346.0 |
| 5 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:412` | 2.6 | 79.6 | 160 | 497.8 |
| 6 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 2.4 | 75.0 | 1,200 | 62.5 |
| 7 | `group_solve_CUDA` |  | 2.3 | 70.3 | 1 | 70,317.1 |
| 8 | `group_solve_CUDA` |  | 1.9 | 59.3 | 1 | 59,344.1 |
| 9 | `apply_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:369` | 1.9 | 57.6 | 80 | 719.4 |
| 10 | `prep_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:187` | 1.6 | 50.9 | 80 | 636.1 |
| 11 | `field_matrix_solve` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:185` | 1.6 | 48.8 | 120 | 406.7 |
| 12 | `viscous_sponge_tendency` | `ClimaAtmos src_parameterized_tendencies_sponge_viscous_sponge.jl:83` | 1.5 | 46.4 | 80 | 580.3 |
| 13 | `gpu_broadcast_kernel_linear` |  | 0.8 | 24.1 | 900 | 26.8 |
| 14 | `gpu_broadcast_kernel_linear` |  | 0.8 | 23.4 | 740 | 31.6 |
| 15 | `gpu_broadcast_kernel_linear` |  | 0.7 | 22.1 | 380 | 58.1 |
| 16 | `additional_tendency` | `ClimaAtmos src_prognostic_equations_remaining_tendency.jl:161` | 0.7 | 21.2 | 80 | 265.1 |
| 17 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:385` | 0.7 | 20.2 | 60 | 336.4 |
| 18 | `explicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:261` | 0.6 | 19.4 | 80 | 242.7 |
| 19 | `gpu_broadcast_kernel_linear` |  | 0.6 | 19.0 | 900 | 21.1 |
| 20 | `apply_tracer_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:567` | 0.6 | 18.7 | 80 | 233.7 |
| 21 | `gpu_broadcast_kernel_linear` |  | 0.6 | 18.0 | 80 | 225.5 |
| 22 | `update_u__advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:527` | 0.6 | 17.5 | 60 | 291.9 |
| 23 | `implicit_wave_core_center_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:103` | 0.6 | 17.5 | 60 | 291.1 |
| 24 | `launch_prognostic_tke` | `ClimaAtmos src_prognostic_equations_column_physics_tke.jl:705` | 0.6 | 17.4 | 20 | 870.0 |
| 25 | `set_implicit_precomputed_quantities` | `ClimaAtmos src_cache_precomputed_quantities.jl:717` | 0.5 | 14.9 | 60 | 247.8 |
