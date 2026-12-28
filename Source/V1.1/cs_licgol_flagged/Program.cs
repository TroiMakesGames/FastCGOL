//main script

using OpenTK.Windowing.Desktop;
using OpenTK.Windowing.Common;
using OpenTK.Graphics.OpenGL4;
using OpenTK.Mathematics;

using System.Collections.Generic;
using System.Diagnostics;   //measuring and logging performance data

//image capture
using SkiaSharp;
using System.IO;
using System.Runtime.InteropServices;

class Program : GameWindow
{
    /* SETUP + simple draw function - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - */

    static int shaderProgram;

    protected override void OnLoad() 
    {
        GL.ClearColor(0.1f, 0.1f, 0.1f, 1);

        shaderProgram = CreateShaderProgram(
            "Shaders/rectangle.vert",
            "Shaders/rectangle.frag"
        );
    }

    public static void DrawGrid(bool[] grid, int worldWidth, int worldHeight, int cellSize)
    {
        List<float> vertices = new List<float>();

        for (int i = 0; i < worldWidth; i++)
        {
            for (int j = 0; j < worldHeight; j++)
            {
                int index = i + j * worldWidth;

                if (!grid[index])
                    continue;

                float x = cellSize * i;
                float y = cellSize * j;

                float left   = (x / 750f) * 2f - 1f;
                float right  = ((x + cellSize) / 750f) * 2f - 1f;
                float top    = 1f - (y / 450f) * 2f;
                float bottom = 1f - ((y + cellSize) / 450f) * 2f;

                // Triangle 1
                vertices.Add(left);
                vertices.Add(top);

                vertices.Add(left);
                vertices.Add(bottom);

                vertices.Add(right);
                vertices.Add(bottom);

                // Triangle 2
                vertices.Add(left);
                vertices.Add(top);

                vertices.Add(right);
                vertices.Add(bottom);

                vertices.Add(right);
                vertices.Add(top);
            }
        }

        int vao = GL.GenVertexArray();
        int vbo = GL.GenBuffer();

        GL.BindVertexArray(vao);
        GL.BindBuffer(BufferTarget.ArrayBuffer, vbo);

        GL.BufferData(
            BufferTarget.ArrayBuffer,
            vertices.Count * sizeof(float),
            vertices.ToArray(),
            BufferUsageHint.StreamDraw
        );

        GL.VertexAttribPointer(
            0,
            2,
            VertexAttribPointerType.Float,
            false,
            2 * sizeof(float),
            0
        );

        GL.EnableVertexAttribArray(0);

        GL.UseProgram(shaderProgram);

        GL.DrawArrays(
            PrimitiveType.Triangles,
            0,
            vertices.Count / 2
        );

        GL.DeleteBuffer(vbo);
        GL.DeleteVertexArray(vao);
    }

    //screencapture func
    public void SaveGeneration(
        bool[] cells,
        int generation,
        int width,
        int height,
        int scale = 3)
    {
        int imageWidth = width * scale;
        int imageHeight = height * scale;

        var info = new SKImageInfo(
            imageWidth,
            imageHeight,
            SKColorType.Rgba8888,
            SKAlphaType.Opaque
        );

        using var bitmap = new SKBitmap(info);

        int rowBytes = bitmap.RowBytes;

        // Allocate pixel buffer
        byte[] pixels = new byte[rowBytes * imageHeight];

        // Temporary buffer for one expanded row
        byte[] row = new byte[rowBytes];

        // Generate image data
        for (int y = 0; y < height; y++)
        {
            Array.Clear(row);

            for (int x = 0; x < width; x++)
            {
                bool alive = cells[y * width + x];

                byte color = alive ? (byte)255 : (byte)0;

                int pixelOffset = x * scale * 4;

                // Write scaled cell pixels
                for (int sx = 0; sx < scale; sx++)
                {
                    int offset = pixelOffset + sx * 4;

                    row[offset]     = color;
                    row[offset + 1] = color;
                    row[offset + 2] = color;
                    row[offset + 3] = 255;
                }
            }

            // Duplicate the completed row vertically
            for (int sy = 0; sy < scale; sy++)
            {
                int destinationOffset = (y * scale + sy) * rowBytes;

                System.Buffer.BlockCopy(
                    row, 0,
                    pixels, destinationOffset,
                    rowBytes
                );
            }
        }

        // Copy entire pixel buffer into SkiaSharp
        Marshal.Copy(
            pixels,
            0,
            bitmap.GetPixels(),
            pixels.Length
        );

        // Encode PNG
        Directory.CreateDirectory("recordings");

        string filename = Path.Combine(
            "recordings",
            $"generation_{generation:D6}.png"
        );

        using var image = SKImage.FromBitmap(bitmap);
        using var data = image.Encode(SKEncodedImageFormat.Png, 100);
        using var stream = File.Create(filename);

        data.SaveTo(stream);
    }

    int CreateShaderProgram(string vertexPath, string fragmentPath) 
    {
        int vertexShader = CreateShader(
            ShaderType.VertexShader,
            vertexPath
        );

        int fragmentShader = CreateShader(
            ShaderType.FragmentShader,
            fragmentPath
        );

        int program = GL.CreateProgram();

        GL.AttachShader(program, vertexShader);
        GL.AttachShader(program, fragmentShader);

        GL.LinkProgram(program);

        GL.DeleteShader(vertexShader);
        GL.DeleteShader(fragmentShader);

        return program;
    }

    int CreateShader(ShaderType type, string path) 
    {
        int shader = GL.CreateShader(type);

        GL.ShaderSource(shader, File.ReadAllText(path));
        GL.CompileShader(shader);

        return shader;
    }

    static void Main() 
    {
        using var window = new Program();
        window.Run();
    }

    /* INSTANTIATION - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - */

    Grid grid;

    int frameCount = 0;
    double fpsTimer = 0;

    //measuring performance data
    int generationCount = 0;
    int maxGenerationCount = 10000;
    long[] times = new long[10000];
    Stopwatch stopwatch = new Stopwatch();

    int worldWidth = -1;

    public Program(): base(GameWindowSettings.Default, new NativeWindowSettings{ClientSize = new Vector2i(GetWorldSize(), GetWorldSize()), Title = "Fast Conways Game of Life"}) 
    {
        worldWidth = GetWorldSize();
        grid = new Grid(worldWidth, worldWidth, 1);
    }

    static int GetWorldSize()
    {
        string seedData = File.ReadAllText("Assets/seed.txt");
        string filtered = seedData.Replace("\n", "");
        return (int)Math.Round(Math.Sqrt(filtered.Length));
    }

    protected override void OnUpdateFrame(FrameEventArgs args) 
    {
        //end case return
        if (generationCount >= maxGenerationCount)
        {
            Close();
            return;
        }

        stopwatch.Restart();

        grid.Update();

        stopwatch.Stop();
        times[generationCount] = stopwatch.ElapsedTicks;
        generationCount +=1;

        SaveGeneration(grid.grid, generationCount, worldWidth, worldWidth, 1);
    }

    protected override void OnRenderFrame(FrameEventArgs args) 
    {
        /*
        GL.Clear(ClearBufferMask.ColorBufferBit);

        DrawGrid(
            grid.grid,
            250,
            150,
            3
        );

        SwapBuffers();
        */
        
        frameCount++;
        fpsTimer += args.Time;

        if (fpsTimer >= 1.0f)
        {
            Title = $"Fast Conways Game of Life - FPS: {frameCount}";

            frameCount = 0;
            fpsTimer = 0;
        }
    }

    //writting performance data after finishing
    protected override void OnUnload()
    {
        using (StreamWriter writer = new StreamWriter("data_cs_licgol_flagged.txt"))
        {
            for (int i = 0; i < generationCount; i++)
            {
                double milliseconds = (double)times[i] / Stopwatch.Frequency * 1000.0;  //convert stopwatch ticks (long) to miliseconds
                writer.WriteLine(milliseconds);
            }
        }

        base.OnUnload();
    }
}