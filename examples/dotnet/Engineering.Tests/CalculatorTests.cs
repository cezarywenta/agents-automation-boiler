using Xunit;
namespace Engineering.Tests;
public static class Calculator { public static int Add(int a, int b) => checked(a + b); }
public class CalculatorTests {
    [Fact] public void Adds() => Assert.Equal(5, Calculator.Add(2, 3));
    [Fact] public void RejectsOverflow() => Assert.Throws<OverflowException>(() => Calculator.Add(int.MaxValue, 1));
}
