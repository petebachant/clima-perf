# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-24 nightly, [build 1717](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1717) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `3fae246d`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 3,046 ms of GPU kernel time in all. The top 25 of 330 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:608` | 16.2 | 494.8 | 3,156 | 156.8 |
| 2 | `launch_column_kernel` | `ClimaAtmos src_prognostic_equations_column_physics_edmf_step.jl:376` | 12.3 | 373.3 | 440 | 848.4 |
| 3 | `call_f_from_thread` |  | 11.4 | 347.3 | 6,312 | 55.0 |
| 4 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:620` | 8.4 | 257.3 | 3,156 | 81.5 |
| 5 | `launch_cov_cache_cf_edmf` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:1785` | 4.3 | 131.7 | 100 | 1,316.8 |
| 6 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 3.9 | 119.0 | 80 | 1,487.9 |
| 7 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:412` | 3.3 | 100.7 | 200 | 503.3 |
| 8 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:376` | 2.6 | 77.7 | 60 | 1,295.3 |
| 9 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 2.5 | 75.6 | 1,200 | 63.0 |
| 10 | `group_solve_CUDA` |  | 2.4 | 73.9 | 1 | 73,886.2 |
| 11 | `group_solve_CUDA` |  | 2.0 | 59.7 | 1 | 59,660.5 |
| 12 | `apply_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:369` | 1.9 | 57.6 | 80 | 720.4 |
| 13 | `prep_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:187` | 1.6 | 50.1 | 80 | 626.3 |
| 14 | `viscous_sponge_tendency` | `ClimaAtmos src_parameterized_tendencies_sponge_viscous_sponge.jl:83` | 1.5 | 46.5 | 80 | 580.9 |
| 15 | `enforce_edmf_updraft_constraints` | `ClimaAtmos src_prognostic_equations_mass_flux_closures.jl:317` | 0.8 | 25.7 | 80 | 321.6 |
| 16 | `assemble_block_rows` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:218` | 0.8 | 24.1 | 60 | 401.5 |
| 17 | `gpu_broadcast_kernel_linear` |  | 0.8 | 23.8 | 900 | 26.5 |
| 18 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:356` | 0.8 | 23.5 | 420 | 56.0 |
| 19 | `gpu_broadcast_kernel_linear` |  | 0.8 | 23.3 | 740 | 31.5 |
| 20 | `gpu_broadcast_kernel_linear` |  | 0.7 | 21.8 | 380 | 57.5 |
| 21 | `additional_tendency` | `ClimaAtmos src_prognostic_equations_remaining_tendency.jl:161` | 0.7 | 21.2 | 80 | 265.6 |
| 22 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:384` | 0.7 | 20.6 | 60 | 343.5 |
| 23 | `explicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:261` | 0.6 | 19.4 | 80 | 242.6 |
| 24 | `gpu_broadcast_kernel_linear` |  | 0.6 | 19.3 | 900 | 21.4 |
| 25 | `apply_tracer_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:567` | 0.6 | 18.8 | 80 | 235.2 |
