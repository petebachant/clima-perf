# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-23 nightly, [build 1716](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1716) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `511dce32`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 5,456 ms of GPU kernel time in all. The top 25 of 330 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `(anonymous)` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_compaction_1m.jl:118` | 58.9 | 3,212.7 | 40 | 80,317.0 |
| 2 | `launch_column_kernel` | `ClimaAtmos src_prognostic_equations_column_physics_edmf_step.jl:376` | 8.2 | 449.7 | 440 | 1,022.0 |
| 3 | `launch_cov_cache_cf_edmf` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:1785` | 2.9 | 157.6 | 100 | 1,576.3 |
| 4 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 2.5 | 135.3 | 80 | 1,691.7 |
| 5 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:412` | 2.1 | 116.6 | 200 | 583.1 |
| 6 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:376` | 1.7 | 94.4 | 60 | 1,573.8 |
| 7 | `group_solve_CUDA` |  | 1.6 | 87.7 | 1 | 87,745.4 |
| 8 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 1.5 | 79.7 | 1,200 | 66.4 |
| 9 | `group_solve_CUDA` |  | 1.2 | 67.8 | 1 | 67,818.6 |
| 10 | `apply_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:369` | 1.2 | 66.3 | 80 | 829.4 |
| 11 | `prep_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:187` | 1.1 | 59.0 | 80 | 737.9 |
| 12 | `viscous_sponge_tendency` | `ClimaAtmos src_parameterized_tendencies_sponge_viscous_sponge.jl:83` | 1.0 | 54.1 | 80 | 676.5 |
| 13 | `enforce_edmf_updraft_constraints` | `ClimaAtmos src_prognostic_equations_mass_flux_closures.jl:317` | 0.5 | 28.8 | 80 | 360.2 |
| 14 | `gpu_broadcast_kernel_linear` |  | 0.5 | 26.6 | 740 | 36.0 |
| 15 | `gpu_broadcast_kernel_linear` |  | 0.5 | 25.8 | 380 | 68.0 |
| 16 | `assemble_block_rows` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:218` | 0.5 | 25.3 | 60 | 421.4 |
| 17 | `gpu_broadcast_kernel_linear` |  | 0.5 | 25.3 | 900 | 28.1 |
| 18 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:384` | 0.4 | 23.9 | 60 | 397.6 |
| 19 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:356` | 0.4 | 23.7 | 420 | 56.5 |
| 20 | `additional_tendency` | `ClimaAtmos src_prognostic_equations_remaining_tendency.jl:161` | 0.4 | 22.9 | 80 | 285.9 |
| 21 | `gpu_broadcast_kernel_linear` |  | 0.4 | 21.1 | 900 | 23.4 |
| 22 | `explicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:261` | 0.4 | 21.0 | 80 | 263.1 |
| 23 | `launch_prognostic_tke` | `ClimaAtmos src_prognostic_equations_column_physics_tke.jl:705` | 0.4 | 21.0 | 20 | 1,052.2 |
| 24 | `apply_tracer_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:567` | 0.4 | 20.9 | 80 | 261.6 |
| 25 | `implicit_wave_core_center_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:103` | 0.4 | 20.6 | 60 | 343.5 |
