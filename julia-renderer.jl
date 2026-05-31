#!/usr/bin/env julia
# Julia renderer for UnicodePlots.jl - reads JSON from stdin, outputs ASCII plot
using UnicodePlots
using JSON
using SparseArrays

to_f64(v) = Float64.(v)
to_str(v) = String.(v)
to_i64(v) = Int64.(v)

function to_matrix(arrs)
    rows = [to_f64(row) for row in arrs]
    hcat(rows...)'
end

function main()
    raw = read(stdin, String)
    input = JSON.parse(raw)

    kind = get(input, "kind", "line")
    data = get(input, "data", Dict())
    opts = get(input, "options", Dict())

    title   = string(get(opts, "title", ""))
    xlabel  = string(get(opts, "xlabel", ""))
    ylabel  = string(get(opts, "ylabel", ""))
    width   = get(opts, "width", 60)
    height  = get(opts, "height", 15)
    kw = (; title, xlabel, ylabel, width, height)

    p = if kind == "line"
        lineplot(to_f64(data["x"]), to_f64(data["y"]); kw...)
    elseif kind == "scatter"
        scatterplot(to_f64(data["x"]), to_f64(data["y"]); kw...)
    elseif kind == "bar"
        labels = get(data, "labels", nothing)
        values = to_f64(data["values"])
        if labels !== nothing
            barplot(to_str(labels), values; kw...)
        else
            barplot(values; kw...)
        end
    elseif kind == "histogram"
        values = to_f64(data["values"])
        nbins = get(data, "bins", nothing)
        if nbins !== nothing
            histogram(values; nbins=nbins, kw...)
        else
            histogram(values; kw...)
        end
    elseif kind == "boxplot"
        groups = to_str(data["groups"])
        values = [to_f64(v) for v in data["values"]]
        boxplot(groups, values; kw...)
    elseif kind == "heatmap"
        extra = haskey(opts, "colormap") ? (colormap=Symbol(opts["colormap"]),) : NamedTuple()
        heatmap(to_matrix(data["matrix"]); kw..., extra...)
    elseif kind == "contour"
        x = to_f64(data["x"]); y = to_f64(data["y"])
        zmat = to_matrix(data["z"])
        contourplot(x, y, (xi, yi) -> begin
            ix = searchsortedfirst(x, xi)
            iy = searchsortedfirst(y, yi)
            return zmat[clamp(iy, 1, size(zmat,1)), clamp(ix, 1, size(zmat,2))]
        end; kw...)
    elseif kind == "spy"
        I = to_i64(data["I"]); J = to_i64(data["J"]); V = to_f64(data["V"])
        m = get(data, "m", maximum(J))
        n = get(data, "n", maximum(I))
        spy(sparse(I, J, V, m, n); kw...)
    elseif kind == "polar"
        polarplot(to_f64(data["theta"]), to_f64(data["r"]); kw...)
    elseif kind == "surface"
        x = to_f64(data["x"]); y = to_f64(data["y"])
        zmat = to_matrix(data["z"])
        surfaceplot(x, y, (xi, yi) -> begin
            ix = searchsortedfirst(x, xi)
            iy = searchsortedfirst(y, yi)
            return zmat[clamp(iy, 1, size(zmat,1)), clamp(ix, 1, size(zmat,2))]
        end; kw...)
    elseif kind == "density"
        densityplot(to_f64(data["x"]), to_f64(data["y"]); kw...)
    else
        error("Unknown plot kind: $kind")
    end
    println(p)
end

main()
