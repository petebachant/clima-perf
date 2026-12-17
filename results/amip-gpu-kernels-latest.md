# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-17 nightly, [build 1695](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1695) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `6277d075`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 2,750 ms of GPU kernel time in all. The top 25 of 300 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `(anonymous)` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_compaction_1m.jl:118` | 53.3 | 1,464.8 | 20 | 73,242.4 |
| 2 | `launch_column_kernel` | `ClimaAtmos src_prognostic_equations_column_physics_edmf_step.jl:376` | 12.5 | 344.3 | 320 | 1,075.9 |
| 3 | `launch_cov_cache_cf_edmf` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:1785` | 2.9 | 79.9 | 60 | 1,332.1 |
| 4 | `group_solve_CUDA` |  | 2.6 | 71.0 | 1 | 70,955.9 |
| 5 | `group_solve_CUDA` |  | 2.2 | 59.8 | 1 | 59,759.7 |
| 6 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:412` | 2.2 | 59.5 | 120 | 495.9 |
| 7 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 2.1 | 58.8 | 40 | 1,469.7 |
| 8 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 1.8 | 50.2 | 760 | 66.0 |
| 9 | `field_matrix_solve` | `ClimaCore src_MatrixFields_field_matrix_solver.jl:185` | 1.2 | 34.0 | 100 | 340.1 |
| 10 | `apply_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:369` | 1.0 | 28.6 | 40 | 715.3 |
| 11 | `prep_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:187` | 0.9 | 25.7 | 40 | 641.7 |
| 12 | `viscous_sponge_tendency` | `ClimaAtmos src_parameterized_tendencies_sponge_viscous_sponge.jl:83` | 0.8 | 23.1 | 40 | 577.6 |
| 13 | `gpu_broadcast_kernel_linear` |  | 0.7 | 19.0 | 700 | 27.1 |
| 14 | `launch_prognostic_tke` | `ClimaAtmos src_prognostic_equations_column_physics_tke.jl:705` | 0.6 | 17.4 | 20 | 870.0 |
| 15 | `gpu_broadcast_kernel_linear` |  | 0.6 | 17.2 | 860 | 20.0 |
| 16 | `gpu_broadcast_kernel_linear` |  | 0.5 | 15.1 | 340 | 44.4 |
| 17 | `gpu_broadcast_kernel_linear` |  | 0.5 | 14.5 | 80 | 181.7 |
| 18 | `gpu_broadcast_kernel_linear` |  | 0.5 | 13.7 | 860 | 15.9 |
| 19 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:385` | 0.5 | 13.3 | 40 | 331.6 |
| 20 | `enforce_edmf_updraft_constraints` | `ClimaAtmos src_prognostic_equations_mass_flux_closures.jl:308` | 0.5 | 12.8 | 40 | 320.5 |
| 21 | `gpu_broadcast_kernel_linear` |  | 0.4 | 12.3 | 400 | 30.8 |
| 22 | `(anonymous)` | `ClimaLand src_shared_utilities_drivers.jl:555` | 0.4 | 11.8 | 80 | 147.2 |
| 23 | `update_u__advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:527` | 0.4 | 11.6 | 40 | 290.9 |
| 24 | `implicit_wave_core_center_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:103` | 0.4 | 11.5 | 40 | 287.0 |
| 25 | `launch_prognostic_tke` | `ClimaAtmos src_prognostic_equations_column_physics_tke.jl:667` | 0.4 | 11.5 | 20 | 573.1 |
