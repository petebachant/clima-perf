# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-01 nightly, [build 1662](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1662) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `83e36da9`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 4,832 ms of GPU kernel time in all. The top 25 of 306 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `set_environment_1m_tendency` | `ClimaAtmos src_cache_microphysics_cache.jl:1375` | 13.4 | 645.4 | 120 | 5,378.0 |
| 2 | `field_matrix_solve` |  | 8.8 | 423.9 | 140 | 3,028.0 |
| 3 | `set_precipitation_velocities` | `ClimaAtmos src_cache_microphysics_cache.jl:336` | 7.8 | 375.2 | 200 | 1,876.2 |
| 4 | `lw_group_optics_CUDA` |  | 5.0 | 240.8 | 16 | 15,048.6 |
| 5 | `copyto_by_slices` | `ClimaCore src_Operators_broadcast.jl:310` | 4.5 | 217.5 | 2,360 | 92.2 |
| 6 | `edmfx_sgs_diffusive_flux_tendency` | `ClimaAtmos src_prognostic_equations_edmfx_sgs_flux.jl:402` | 2.7 | 130.6 | 80 | 1,632.1 |
| 7 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:806` | 2.5 | 121.1 | 320 | 378.4 |
| 8 | `sw_group_optics_CUDA` |  | 2.3 | 110.4 | 14 | 7,883.1 |
| 9 | `edmfx_sgs_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:427` | 2.2 | 106.2 | 80 | 1,328.0 |
| 10 | `set_covariance_cache_loop` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:793` | 2.2 | 103.9 | 120 | 865.9 |
| 11 | `update_sgs_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2032` | 2.1 | 100.4 | 80 | 1,254.9 |
| 12 | `fill_column_max` | `ClimaAtmos src_cache_microphysics_cache.jl:93` | 2.0 | 97.1 | 1,200 | 80.9 |
| 13 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:2957` | 1.9 | 90.4 | 80 | 1,129.6 |
| 14 | `lw_group_sweeps_CUDA` |  | 1.8 | 85.1 | 16 | 5,321.5 |
| 15 | `update_sgs_u__and__a_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:3360` | 1.5 | 72.1 | 80 | 901.1 |
| 16 | `horizontal_advection_tendency` |  | 1.4 | 66.6 | 40 | 1,665.4 |
| 17 | `sw_group_sweeps_CUDA` |  | 1.2 | 60.4 | 14 | 4,311.7 |
| 18 | `update_diffusion_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:1546` | 1.2 | 59.7 | 80 | 745.7 |
| 19 | `sedimentation_rate_pair` | `ClimaAtmos src_prognostic_equations_advection.jl:870` | 1.2 | 58.4 | 320 | 182.4 |
| 20 | `set_implicit_precomputed_quantities_core` |  | 1.2 | 57.8 | 320 | 180.6 |
| 21 | `implicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_implicit_implicit_tendency.jl:353` | 1.2 | 57.4 | 80 | 717.6 |
| 22 | `update_sgs_massflux_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:3118` | 1.1 | 53.1 | 80 | 663.3 |
| 23 | `set_updraft_microphysics_tendency_cache` | `ClimaAtmos src_cache_microphysics_cache.jl:1747` | 1.1 | 51.1 | 40 | 1,278.1 |
| 24 | `set_prognostic_edmf_precomputed_quantities_environment` |  | 1.0 | 49.3 | 160 | 308.3 |
| 25 | `vertical_advection_of_water_tendency` | `ClimaAtmos src_prognostic_equations_water_advection.jl:127` | 0.9 | 42.1 | 80 | 526.1 |
